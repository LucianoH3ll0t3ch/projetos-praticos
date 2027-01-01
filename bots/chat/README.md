# Bots de Chat

Bots para automação de atendimento em plataformas de apostas (Valor.bet, Lafa.bet) e chat genérico.

## Arquivos

| Arquivo | Descrição |
|---------|-----------|
| `BOT_CHAT_PRIMARY.py` | Bot principal com respostas em espanhol para depósitos, saques, bônus, verificação de email |
| `botchat.py` | Bot de chat genérico |
| `chatbot.py` | Chatbot simples |
| `chatbot2.py` | Chatbot v2 |
| `bot_chat_aut_esp.py` | Bot chat automatizado em espanhol |

## BOT_CHAT_PRIMARY.py

Sistema de respostas automáticas para:
- Depósitos (prazo 24h)
- Saques (15min a 7 dias)
- Bônus e rollover
- Códigos promocionais
- Verificação de email
- Suporte geral com solicitação de prints

**Dependências:** `customtkinter`, `pyautogui`
