import google.generativeai as genai
#teste para conexao da api do chatgpt 2023
genai.configure(api_key="AIzaSyBt9hbr42sWnQ8ITqrjuHUnyJkIUrtGl34")

model = genai.GenerativeModel('gemini-2.5-flash')

response = model.generate_content("Olá, quem é você?")
print(response.text)
