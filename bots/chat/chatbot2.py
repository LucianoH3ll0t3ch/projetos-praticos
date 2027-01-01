import google.generativeai as genai
import pyttsx3
import tkinter as tk
from tkinter import scrolledtext
import threading
import os
import subprocess
import json
from datetime import datetime
import telebot
from openai import OpenAI

# ================== CHAVES ==================
GEMINI_API_KEY = "AIzaSyBt9hbr42sWnQ8ITqrjuHUnyJkIUrtGl34"
GROQ_API_KEY = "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"
DEEPSEEK_API_KEY = "sk-50ffc1e684fb41a7afe3d2ac08e671db"

genai.configure(api_key=GEMINI_API_KEY)

groq_client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")
deepseek_client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")

TELEGRAM_TOKEN = "8716699613:AAFmvF17R9Fv_KLAPttUUyJ2r_C3EQrZcHk"
bot = telebot.TeleBot(TELEGRAM_TOKEN)

# ================== CACHE ==================
CACHE_FILE = "jarvis_cache.json"

def carregar_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def salvar_cache(cache):
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

cache_respostas = carregar_cache()

# ================== VOZ ==================
engine = pyttsx3.init()
engine.setProperty('rate', 152)

def speak(text):
    try:
        engine.say(text[:250])
        engine.runAndWait()
    except:
        pass

def salvar_log(mensagem):
    with open("jarvis_log.txt", "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {mensagem}\n")

# ================== CHAMADA IA - GEMINI PRIMÁRIA ==================
def chamar_ia(mensagem):
    if mensagem in cache_respostas:
        return cache_respostas[mensagem], "Cache Local"

    # ================== 1. GEMINI (PRIMÁRIA) ==================
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        system_prompt = "Você é Jarvis, um assistente extremamente detalhista, útil e organizado."
        response = model.generate_content(system_prompt + "\n\nUsuário: " + mensagem)
        resposta = response.text.strip()
        cache_respostas[mensagem] = resposta
        salvar_cache(cache_respostas)
        return resposta, "Gemini 2.5 Flash"
    except Exception as e:
        salvar_log(f"Gemini falhou: {str(e)}")
        print(f"⚠️ Gemini falhou, tentando próxima IA...")

    # ================== 2. Groq ==================
    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": "Você é Jarvis, assistente detalhista."},
                      {"role": "user", "content": mensagem}],
            temperature=0.75,
            max_tokens=1300
        )
        resposta = response.choices[0].message.content.strip()
        cache_respostas[mensagem] = resposta
        salvar_cache(cache_respostas)
        return resposta, "Groq (Llama 3.3)"
    except:
        pass

    # ================== 3. DeepSeek ==================
    try:
        response = deepseek_client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "system", "content": "Você é Jarvis."},
                      {"role": "user", "content": mensagem}],
            temperature=0.75,
            max_tokens=1300
        )
        resposta = response.choices[0].message.content.strip()
        cache_respostas[mensagem] = resposta
        salvar_cache(cache_respostas)
        return resposta, "DeepSeek"
    except:
        return "Todas as IAs estão indisponíveis no momento. Tente novamente mais tarde.", "Erro"


# ================== COMANDOS ==================
def executar_comando_sistema(texto):
    texto = texto.lower().strip()
    if any(x in texto for x in ["ipconfig", "rede local"]):
        subprocess.Popen('cmd.exe /c ipconfig /all', shell=True)
        return "Comando ipconfig executado.", "system"
    elif "cmd" in texto:
        subprocess.Popen('cmd.exe', shell=True)
        return "Prompt de Comando aberto.", "system"
    return None, None


# ================== TELEGRAM ==================
@bot.message_handler(func=lambda message: True)
def telegram_handler(message):
    if not message.text: return

    text = message.text.strip()
    chat_id = message.chat.id

    try:
        app.add_message_telegram(text, chat_id)
    except:
        pass

    bot.send_message(chat_id, "🤖 Jarvis processando...")

    system_result, _ = executar_comando_sistema(text)
    if system_result:
        resposta = system_result
        ia = "Sistema"
    else:
        resposta, ia = chamar_ia(text)

    bot.send_message(chat_id, f"**Jarvis ({ia})**\n\n{resposta}")


# ================== INTERFACE TKINTER ==================
class JarvisGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("JARVIS - PC + Telegram")
        self.root.geometry("1220x880")
        self.root.configure(bg="#0a0a0a")

        tk.Label(self.root, text="⚡ JARVIS - PC + TELEGRAM ⚡", 
                font=("Consolas", 28, "bold"), fg="#00ff41", bg="#0a0a0a").pack(pady=15)

        self.chat_area = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, font=("Consolas", 11),
                                                  bg="#0a0a0a", fg="#00ff41", padx=15, pady=10)
        self.chat_area.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        self.chat_area.config(state='disabled')

        self.chat_area.tag_config("user", foreground="#00b8ff")
        self.chat_area.tag_config("jarvis", foreground="#00ff41")
        self.chat_area.tag_config("telegram", foreground="#ffaa00")
        self.chat_area.tag_config("system", foreground="#ff00ff")

        input_frame = tk.Frame(self.root, bg="#0a0a0a")
        input_frame.pack(padx=20, pady=10, fill=tk.X)

        self.entry = tk.Entry(input_frame, font=("Consolas", 12), bg="#1a1a1a", fg="#00ff41",
                             insertbackground="#00ff41", relief="solid", bd=2)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=12)
        self.entry.bind("<Return>", self.send_message)

        send_btn = tk.Button(input_frame, text="ENVIAR", font=("Consolas", 11, "bold"),
                            bg="#00ff41", fg="black", command=self.send_message, width=15)
        send_btn.pack(side=tk.RIGHT, padx=(10, 0))

        self.add_message("Sistema", "JARVIS iniciado!\nGemini é a IA Primária (com fallback automático).", "system")

    def add_message(self, sender, message, role="jarvis"):
        self.chat_area.config(state='normal')
        timestamp = datetime.now().strftime("%H:%M")
        self.chat_area.insert(tk.END, f"[{timestamp}] {sender}: {message}\n\n", role)
        self.chat_area.config(state='disabled')
        self.chat_area.see(tk.END)

    def add_message_telegram(self, user_text, chat_id):
        self.chat_area.config(state='normal')
        timestamp = datetime.now().strftime("%H:%M")
        self.chat_area.insert(tk.END, f"[{timestamp}] Telegram > {user_text}\n", "telegram")
        self.chat_area.config(state='disabled')
        self.chat_area.see(tk.END)

    def send_message(self, event=None):
        user_message = self.entry.get().strip()
        if not user_message: return
        self.add_message("Você", user_message, "user")
        self.entry.delete(0, tk.END)
        threading.Thread(target=self.process_response, args=(user_message,), daemon=True).start()

    def process_response(self, user_message):
        system_result, _ = executar_comando_sistema(user_message)
        if system_result:
            self.add_message("Sistema", system_result, "system")
        else:
            resposta, ia_usada = chamar_ia(user_message)
            self.add_message(ia_usada, resposta, "jarvis")


# ================== EXECUÇÃO ==================
if __name__ == "__main__":
    print("🚀 Iniciando JARVIS - Gemini como Primária...")

    telegram_thread = threading.Thread(target=bot.polling, daemon=True)
    telegram_thread.start()

    app = JarvisGUI()
    app.root.mainloop()