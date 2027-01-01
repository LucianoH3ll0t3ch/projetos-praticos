

from groq import Groq

client = Groq(api_key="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")   # Pegue em: https://console.groq.com

def chatbot(mensagem, historico=[]):
    historico.append({"role": "user", "content": mensagem})
    
    response = client.chat.completions.create(
        model="deepseek-r1",   # ou "deepseek-r1", "gemma2-9b-it" "llama-3.3-70b-versatile"
        messages=historico,
        temperature=0.7,
        max_tokens=1024
    )
    
    resposta = response.choices[0].message.content
    historico.append({"role": "assistant", "content": resposta})
    return resposta