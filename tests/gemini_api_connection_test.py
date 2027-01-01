import os
import google.generativeai as genai
# Teste de conexão API Gemini
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("ERRO: GEMINI_API_KEY não configurada nas variáveis de ambiente")
    exit(1)
genai.configure(api_key=api_key)

model = genai.GenerativeModel("gemini-1.5-flash")

response = model.generate_content("Ola, quem e voce?")
print(response.text)