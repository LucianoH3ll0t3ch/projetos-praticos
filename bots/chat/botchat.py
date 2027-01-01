# telegram_ollama_tinyllama.py
import asyncio
import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import requests
import aiohttp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    filters, ContextTypes
)
import logging
from dotenv import load_dotenv
import os

# Carrega variáveis de ambiente
load_dotenv()

# Configuração de logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Configurações
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', 'SEU_TOKEN_AQUI')
OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434')
MODEL_NAME = 'tinyllama'  # Definido para tinyllama
MAX_HISTORY = 30  # TinyLlama tem contexto menor, vamos usar 30 mensagens
MAX_TOKENS = 512  # TinyLlama é mais rápido com respostas mais curtas
TEMPERATURE = 0.7

# Configuração do SQLite para Python 3.12+
def adapt_datetime(dt):
    return dt.isoformat()

def convert_datetime(s):
    return datetime.fromisoformat(s.decode('utf-8'))

sqlite3.register_adapter(datetime, adapt_datetime)
sqlite3.register_converter("timestamp", convert_datetime)

class Database:
    def __init__(self, db_path='bot_memory.db'):
        self.conn = sqlite3.connect(
            db_path, 
            check_same_thread=False,
            detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
        )
        self.init_db()
    
    def init_db(self):
        cursor = self.conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                temperature REAL DEFAULT 0.7,
                max_tokens INTEGER DEFAULT 512,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_active TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                role TEXT,
                content TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id INTEGER PRIMARY KEY,
                system_prompt TEXT,
                response_length TEXT DEFAULT 'short',
                creativity INTEGER DEFAULT 70,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        self.conn.commit()
    
    def get_or_create_user(self, user_id, username, first_name, last_name):
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        
        if not user:
            cursor.execute('''
                INSERT INTO users (user_id, username, first_name, last_name, last_active)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, username, first_name, last_name, datetime.now()))
            self.conn.commit()
            cursor.execute('''
                INSERT INTO user_settings (user_id, system_prompt, response_length, creativity)
                VALUES (?, ?, ?, ?)
            ''', (user_id, "Você é um assistente amigável e prestativo. Seja conciso e direto.", "short", 70))
            self.conn.commit()
            return True
        else:
            cursor.execute('UPDATE users SET last_active = ? WHERE user_id = ?', 
                         (datetime.now(), user_id))
            self.conn.commit()
            return False
    
    def add_message(self, user_id, role, content):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO conversations (user_id, role, content, timestamp)
            VALUES (?, ?, ?, ?)
        ''', (user_id, role, content, datetime.now()))
        self.conn.commit()
        
        # Mantém apenas as últimas MAX_HISTORY mensagens
        cursor.execute('''
            DELETE FROM conversations WHERE user_id = ? AND id NOT IN (
                SELECT id FROM conversations WHERE user_id = ? 
                ORDER BY timestamp DESC LIMIT ?
            )
        ''', (user_id, user_id, MAX_HISTORY))
        self.conn.commit()
    
    def get_conversation_history(self, user_id, limit=MAX_HISTORY):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT role, content FROM conversations 
            WHERE user_id = ? 
            ORDER BY timestamp ASC 
            LIMIT ?
        ''', (user_id, limit))
        return cursor.fetchall()
    
    def clear_history(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM conversations WHERE user_id = ?', (user_id,))
        self.conn.commit()
    
    def get_user_settings(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT us.system_prompt, us.response_length, us.creativity, u.temperature, u.max_tokens
            FROM user_settings us
            JOIN users u ON u.user_id = us.user_id
            WHERE us.user_id = ?
        ''', (user_id,))
        result = cursor.fetchone()
        if result:
            return {
                'system_prompt': result[0] if result[0] else "Você é um assistente amigável e prestativo. Seja conciso.",
                'response_length': result[1] if result[1] else "short",
                'creativity': result[2] if result[2] else 70,
                'temperature': result[3] if result[3] else 0.7,
                'max_tokens': result[4] if result[4] else 512
            }
        return {
            'system_prompt': "Você é um assistente amigável e prestativo. Seja conciso.",
            'response_length': "short",
            'creativity': 70,
            'temperature': 0.7,
            'max_tokens': 512
        }
    
    def update_user_settings(self, user_id, **kwargs):
        cursor = self.conn.cursor()
        for key, value in kwargs.items():
            if key in ['system_prompt', 'response_length', 'creativity']:
                cursor.execute(f'UPDATE user_settings SET {key} = ? WHERE user_id = ?', 
                             (value, user_id))
            elif key in ['temperature', 'max_tokens']:
                cursor.execute(f'UPDATE users SET {key} = ? WHERE user_id = ?', 
                             (value, user_id))
        self.conn.commit()

class OllamaTelegramBot:
    def __init__(self, token: str, ollama_url: str):
        self.token = token
        self.ollama_url = ollama_url
        self.model = MODEL_NAME
        self.db = Database()
        self.application = Application.builder().token(token).build()
        self.setup_handlers()
        
        # Verifica se o modelo está disponível
        self.check_model()
    
    def check_model(self):
        """Verifica se o TinyLlama está disponível"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags")
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [m['name'] for m in models]
                
                if any('tinyllama' in m for m in model_names):
                    logger.info("✅ TinyLlama encontrado e pronto para uso!")
                    return True
                else:
                    logger.error("❌ TinyLlama não encontrado! Instale com: ollama pull tinyllama")
                    return False
            else:
                logger.error("❌ Erro ao conectar ao Ollama")
                return False
        except Exception as e:
            logger.error(f"❌ Erro ao verificar modelo: {e}")
            return False
    
    def setup_handlers(self):
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("clear", self.clear_command))
        self.application.add_handler(CommandHandler("stats", self.stats_command))
        self.application.add_handler(CommandHandler("config", self.config_command))
        self.application.add_handler(CallbackQueryHandler(self.config_callback))
        self.application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND, self.handle_message
        ))
        self.application.add_error_handler(self.error_handler)
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        is_new = self.db.get_or_create_user(
            user.id, user.username, user.first_name, user.last_name
        )
        
        welcome_msg = (
            f"🤖 *Olá {user.first_name}!*\n\n"
            f"Bem-vindo ao bot com *TinyLlama* 🦙\n\n"
            f"✨ *Características:*\n"
            f"• 🚀 *Super rápido* e leve\n"
            f"• 💬 Respostas concisas e diretas\n"
            f"• 💰 *100% gratuito* e sem limitações\n"
            f"• 🧠 Memória das conversas\n"
            f"• 🔧 Configurações personalizáveis\n\n"
            f"📝 *Comandos:*\n"
            f"/help - Ver todos os comandos\n"
            f"/clear - Limpar histórico\n"
            f"/config - Configurar IA\n"
            f"/stats - Ver estatísticas\n\n"
            f"_Basta digitar sua mensagem!_\n"
        )
        
        await update.message.reply_text(welcome_msg, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_text = (
            "📚 *Comandos do Bot (TinyLlama)*\n\n"
            "*Conversação:*\n"
            "• Digite qualquer mensagem para conversar\n"
            "/clear - Limpa o histórico\n\n"
            
            "*Configuração:*\n"
            "/config - Ajustar criatividade e tamanho\n"
            "/stats - Ver estatísticas\n\n"
            
            "*Informações:*\n"
            "/start - Reiniciar bot\n"
            "/help - Esta ajuda\n\n"
            
            "*Dicas para TinyLlama:*\n"
            "• Faça perguntas diretas e objetivas\n"
            "• O modelo é ótimo para respostas rápidas\n"
            "• Ideal para tarefas simples e conversas casuais\n\n"
            
            "_Powered by TinyLlama - IA leve e rápida_ 🦙"
        )
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def config_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        keyboard = [
            [InlineKeyboardButton("🎨 Criatividade", callback_data="config_creativity")],
            [InlineKeyboardButton("📏 Tamanho da Resposta", callback_data="config_length")],
            [InlineKeyboardButton("🌡️ Temperatura", callback_data="config_temperature")],
            [InlineKeyboardButton("🔙 Voltar", callback_data="config_back")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "⚙️ *Configurações do TinyLlama*\n\n"
            "Escolha o que deseja ajustar:",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    
    async def config_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        data = query.data
        
        if data == "config_creativity":
            keyboard = [
                [InlineKeyboardButton("😴 Conservador (30%)", callback_data="creativity_30")],
                [InlineKeyboardButton("⚖️ Equilibrado (50%)", callback_data="creativity_50")],
                [InlineKeyboardButton("🚀 Criativo (70%)", callback_data="creativity_70")],
                [InlineKeyboardButton("🎨 Muito Criativo (90%)", callback_data="creativity_90")],
                [InlineKeyboardButton("🔙 Voltar", callback_data="config_back")]
            ]
            await query.edit_message_text(
                "🎨 *Nível de Criatividade*\n\n"
                "Quanto mais criativo, mais original são as respostas:",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        
        elif data.startswith("creativity_"):
            creativity = int(data.split("_")[1])
            temperature = creativity / 100
            self.db.update_user_settings(user_id, creativity=creativity, temperature=temperature)
            await query.edit_message_text(
                f"✅ Criatividade ajustada para {creativity}%!\n"
                f"Temperatura: {temperature}\n\n"
                f"*Dica:* Valores mais altos = respostas mais criativas",
                parse_mode='Markdown'
            )
        
        elif data == "config_length":
            keyboard = [
                [InlineKeyboardButton("📝 Curto (200 tokens)", callback_data="length_short")],
                [InlineKeyboardButton("📄 Médio (400 tokens)", callback_data="length_medium")],
                [InlineKeyboardButton("📚 Longo (600 tokens)", callback_data="length_long")],
                [InlineKeyboardButton("🔙 Voltar", callback_data="config_back")]
            ]
            await query.edit_message_text(
                "📏 *Tamanho das Respostas*\n\n"
                "TinyLlama é mais rápido com respostas curtas:",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        
        elif data.startswith("length_"):
            length_map = {
                "short": 200, "medium": 400, "long": 600
            }
            length_type = data.split("_")[1]
            max_tokens = length_map[length_type]
            self.db.update_user_settings(user_id, response_length=length_type, max_tokens=max_tokens)
            await query.edit_message_text(
                f"✅ Tamanho ajustado para {length_type}! ({max_tokens} tokens)",
                parse_mode='Markdown'
            )
        
        elif data == "config_temperature":
            keyboard = [
                [InlineKeyboardButton("❄️ Preciso (0.3)", callback_data="temp_0.3")],
                [InlineKeyboardButton("🌡️ Equilibrado (0.7)", callback_data="temp_0.7")],
                [InlineKeyboardButton("🔥 Criativo (1.0)", callback_data="temp_1.0")],
                [InlineKeyboardButton("🔙 Voltar", callback_data="config_back")]
            ]
            await query.edit_message_text(
                "🌡️ *Temperatura*\n\n"
                "Controla a aleatoriedade:\n"
                "• 0.3 = Previsível\n"
                "• 0.7 = Natural\n"
                "• 1.0 = Criativo",
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        
        elif data.startswith("temp_"):
            temperature = float(data.split("_")[1])
            self.db.update_user_settings(user_id, temperature=temperature)
            await query.edit_message_text(
                f"✅ Temperatura ajustada para {temperature}!",
                parse_mode='Markdown'
            )
        
        elif data == "config_back":
            await self.config_command(update, context)
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        history = self.db.get_conversation_history(user_id)
        
        user_msgs = sum(1 for role, _ in history if role == 'user')
        bot_msgs = sum(1 for role, _ in history if role == 'assistant')
        
        settings = self.db.get_user_settings(user_id)
        
        stats_text = (
            f"📊 *Estatísticas do TinyLlama*\n\n"
            f"🤖 *Modelo:* `{self.model}`\n"
            f"💬 *Total mensagens:* {user_msgs + bot_msgs}\n"
            f"📝 *Você enviou:* {user_msgs}\n"
            f"✨ *Eu respondi:* {bot_msgs}\n"
            f"🧠 *Histórico:* {len(history)} mensagens\n\n"
            
            f"⚙️ *Configurações atuais:*\n"
            f"• Criatividade: {settings['creativity']}%\n"
            f"• Temperatura: {settings['temperature']}\n"
            f"• Tamanho: {settings['response_length']}\n\n"
            
            f"⚡ *TinyLlama está rodando localmente e de graça!*"
        )
        await update.message.reply_text(stats_text, parse_mode='Markdown')
    
    async def clear_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        self.db.clear_history(user_id)
        await update.message.reply_text(
            "🧹 *Histórico limpo!*\n\n"
            "Agora podemos começar uma nova conversa. "
            "Digite algo para começarmos! 🦙",
            parse_mode='Markdown'
        )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        user_message = update.message.text
        
        # Comando para mudar prompt do sistema
        if user_message.startswith('/setprompt'):
            prompt = user_message[10:].strip()
            if prompt:
                self.db.update_user_settings(user_id, system_prompt=prompt)
                await update.message.reply_text(
                    "✅ *Prompt do sistema atualizado!*\n\n"
                    f"Novo comportamento: `{prompt[:100]}...`",
                    parse_mode='Markdown'
                )
            return
        
        # Mostra indicador de digitação
        await update.message.chat.send_action(action="typing")
        
        # Adiciona ao histórico
        self.db.add_message(user_id, "user", user_message)
        
        # Busca histórico e configurações
        history = self.db.get_conversation_history(user_id)
        settings = self.db.get_user_settings(user_id)
        
        # Prepara o prompt com contexto
        context_messages = []
        
        # Adiciona prompt do sistema (adaptado para TinyLlama)
        system_prompt = settings.get('system_prompt', "")
        if system_prompt:
            # TinyLlama funciona melhor com prompts mais diretos
            context_messages.append({"role": "system", "content": system_prompt})
        
        # Adiciona histórico (limitado para TinyLlama)
        for role, content in history[-MAX_HISTORY:]:
            context_messages.append({"role": role, "content": content})
        
        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": self.model,
                    "messages": context_messages,
                    "stream": False,
                    "options": {
                        "temperature": settings.get('temperature', 0.7),
                        "num_predict": settings.get('max_tokens', 512),
                        "top_p": 0.9,
                        "top_k": 40,
                        "repeat_penalty": 1.1,
                        "stop": ["\nUser:", "\nUsuário:"]  # Paradas para TinyLlama
                    }
                }
                
                async with session.post(
                    f"{self.ollama_url}/api/chat",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)  # Timeout menor para TinyLlama
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        bot_response = result.get('message', {}).get('content', "🦙 Desculpe, não consegui processar.")
                        
                        # Salva resposta
                        self.db.add_message(user_id, "assistant", bot_response)
                        
                        # Envia a resposta
                        if len(bot_response) > 4000:
                            for i in range(0, len(bot_response), 4000):
                                await update.message.reply_text(
                                    bot_response[i:i+4000],
                                    parse_mode='Markdown'
                                )
                        else:
                            await update.message.reply_text(bot_response, parse_mode='Markdown')
                    else:
                        error_text = await response.text()
                        await update.message.reply_text(
                            f"❌ Erro: {response.status}\n"
                            f"Verifique se o TinyLlama está instalado:\n"
                            f"`ollama pull tinyllama`",
                            parse_mode='Markdown'
                        )
        
        except asyncio.TimeoutError:
            await update.message.reply_text(
                "⏰ *Tempo esgotado*\n\n"
                "O TinyLlama está demorando para responder. "
                "Tente uma pergunta mais simples ou verifique se o Ollama está rodando bem.",
                parse_mode='Markdown'
            )
        except aiohttp.ClientError as e:
            await update.message.reply_text(
                f"❌ *Erro de conexão*\n\n"
                f"Não foi possível conectar ao Ollama.\n"
                f"Verifique se está rodando: `ollama serve`\n\n"
                f"Detalhes: {str(e)[:100]}",
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"Erro inesperado: {str(e)}")
            await update.message.reply_text(
                f"❌ *Erro inesperado:* {str(e)[:200]}\n\n"
                f"Tente novamente ou use /clear para limpar o histórico.",
                parse_mode='Markdown'
            )
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        logger.error(f"Erro: {context.error}")
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ Ocorreu um erro. Tente novamente ou use /help para ajuda."
            )
    
    def run(self):
        """Inicia o bot"""
        logger.info("🦙 Bot TinyLlama iniciado!")
        logger.info(f"🎯 Modelo: {self.model}")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)

# Ponto de entrada principal
if __name__ == '__main__':
    # Verifica se o token está configurado
    if not TELEGRAM_TOKEN or TELEGRAM_TOKEN == 'SEU_TOKEN_AQUI':
        print("❌ Configure o TELEGRAM_TOKEN no arquivo .env")
        print("Crie um arquivo .env com:")
        print("TELEGRAM_TOKEN=seu_token_aqui")
        exit(1)
    
    # Verifica se o Ollama está rodando
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags")
        if response.status_code != 200:
            print(f"⚠️  Ollama não respondeu em {OLLAMA_URL}")
            print("Certifique-se que o Ollama está rodando: ollama serve")
        else:
            print("✅ Ollama está rodando!")
    except:
        print(f"⚠️  Não foi possível conectar ao Ollama em {OLLAMA_URL}")
        print("Certifique-se que o Ollama está rodando: ollama serve")
    
    # Inicia o bot
    bot = OllamaTelegramBot(TELEGRAM_TOKEN, OLLAMA_URL)
    
    # Verificação final
    if not bot.check_model():
        print("\n⚠️  TinyLlama não encontrado!")
        print("Instale com: ollama pull tinyllama")
        print("\nContinuando mesmo assim...")
    
    bot.run()