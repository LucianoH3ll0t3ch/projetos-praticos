# Projetos Práticos

Repositório organizado com projetos de estudo, automações, bots e ferramentas em Python, C/C++ e Web.

## Estrutura

```
projetos-praticos/
├── bots/                 # Bots de automação e chat
│   ├── chat/             # Bots de chat (Valor.bet/Lafa.bet, etc.)
│   ├── crm/              # Automação CRM
│   ├── whatsapp/         # Bots WhatsApp
│   └── audio/            # Assistentes de áudio
├── studies/              # Projetos de estudo e aprendizado
│   ├── python/           # Exercícios e projetos Python
│   ├── c/                # Exercícios C/C++
│   └── web/              # Projetos web (HTML/CSS/JS)
├── tools/                # Ferramentas utilitárias
│   ├── monitor/          # Monitoramento de rede/sistema
│   ├── wifi/             # Ferramentas WiFi
│   └── system/           # Scripts de sistema
├── data/                 # Arquivos de dados (JSON, DB, logs)
├── tests/                # Testes e experimentos
├── docs/                 # Documentação e specs
├── .github/workflows/    # CI/CD
├── .gitignore
└── README.md
```

## Bots

### Chat (`bots/chat/`)
- **BOT_CHAT_PRIMARY.py** - Bot principal para Valor.bet/Lafa.bet (respostas automáticas em espanhol)
- **botchat.py** - Bot de chat genérico
- **chatbot.py / chatbot2.py** - Implementações de chatbot
- **bot_chat_aut_esp.py** - Bot chat em espanhol

### CRM (`bots/crm/`)
- **automacao_envio_chat_crm_retorno.py** - Automação envio chat CRM com retorno

### WhatsApp (`bots/whatsapp/`)
- **bot_arab.py** - Bot WhatsApp avançado
- **bot_automatizador_de_chat.py** - Automatizador de chat WhatsApp

### Áudio (`bots/audio/`)
- **pj_em_audio_assistente_virtual.py** - Assistente virtual com áudio
- **pjaudio.py** - Utilitários de áudio

## Estudos

### Python (`studies/python/`)
- **calculadora_em_python.py** - Calculadora básica
- **estoque.py** - Sistema de estoque com classe Produto
- **funcao_capturade_dados.py** - Captura de dados
- **loop_def.py** - Exemplos de loops
- **salva_est.py** - Salvamento de estado
- **selenium.py** - Automação web com Selenium
- **tradutor.py** - Tradutor simples
- **pj_tradutor_autom.py** - Tradutor automático

### C (`studies/c/`)
- **calculadora_basica.c** - Calculadora em C

### Web (`studies/web/`)
- Projetos HTML/CSS/JS (movidos de P-ginas-web)

## Ferramentas

### Monitor (`tools/monitor/`)
- **monitor.py** - Monitoramento de sistema
- **monitorrede.py** - Monitoramento de rede

### WiFi (`tools/wifi/`)
- **wifi.py** - Ferramentas WiFi
- **wifi_sping.py** - WiFi scanning/ping

### Sistema (`tools/system/`)
- **reiniciarserverfilmagem.py** - Reinicialização de servidor de filmagem
- **reiniciarserverfilmagem.spec** - Spec PyInstaller

## Dados (`data/`)
Arquivos de dados, logs, cache e configurações:
- `bot_memory.db` - Banco SQLite de memória do bot
- `clientes.json` - Dados de clientes
- `jarvis_cache.json / jarvis_log.txt` - Cache e logs do Jarvis
- `log_dispositivos_wifi.txt` - Log de dispositivos WiFi
- `iacomapi.txt / pythonia.txt` - Dados de APIs

## Testes (`tests/`)
- `teste.py`, `testesia.py`, `testess.py` - Scripts de teste

## Documentação (`docs/`)
- `loop_def.spec`, `monitor.spec` - Specs PyInstaller

---

## Como usar

```bash
# Clonar
git clone https://github.com/LucianoH3ll0t3ch/projetos-praticos.git
cd projetos-praticos

# Instalar dependências (exemplo)
pip install customtkinter pyautogui pandas openpyxl selenium
```

---

## Licença

Projetos pessoais de estudo e automação.
