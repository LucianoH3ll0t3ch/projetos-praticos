# Dados

Arquivos de dados, logs, cache e configurações dos projetos.

## Arquivos

| Arquivo | Tipo | Descrição |
|---------|------|-----------|
| `bot_memory.db` | SQLite | Banco de memória do bot (conversas, contexto) |
| `clientes.json` | JSON | Cadastro de clientes |
| `jarvis_cache.json` | JSON | Cache do assistente Jarvis |
| `jarvis_log.txt` | Log | Logs do Jarvis |
| `log_dispositivos_wifi.txt` | Log | Log de dispositivos conectados WiFi |
| `iacomapi.txt` | Texto | Dados da API IACOM |
| `pythonia.txt` | Texto | Dados PythonIA |
| `clima` | Texto | Dados de clima (arquivo vazio) |

> **Nota:** Arquivos sensíveis (`.env`, tokens) não são versionados. Ver `.gitignore`.
