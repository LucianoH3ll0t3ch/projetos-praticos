# ⚠️ ARQUIVO VULNERÁVEL - APENAS PARA ESTUDO DE SEGURANÇA ⚠️
# NÃO EXECUTE EM PRODUÇÃO!
# Vulnerabilidade: RCE (Remote Code Execution) via shell=True + input do usuário
# Este arquivo foi movido para tests/vulnerable/ para isolamento.

"""
EXEMPLO DE VULNERABILIDADE CRÍTICA:

@app.route('/exec')
def execute():
    cmd = request.args.get('cmd')  # Input do usuário SEM validação

    result = subprocess.run(
        cmd,                    # String concatenada diretamente
        shell=True,             # PERMITE INJECTION DE COMANDOS
        capture_output=True,
        text=True,
        timeout=10
    )

EXPLOIT EXEMPLO:
    GET /exec?cmd=cat%20/etc/passwd
    GET /exec?cmd=rm%20-rf%20/

CORREÇÃO SEGURA:
    - NUNCA use shell=True com input do usuário
    - Use allowlist de comandos permitidos
    - Use subprocess.run(["comando", "arg1", "arg2"], shell=False)
    - Valide e sanitize TODOS os inputs
"""

# Código original vulnerável (COMENTADO PARA SEGURANÇA):
# from flask import Flask, request
# import subprocess
#
# app = Flask(__name__)
#
# @app.route('/exec')
# def execute():
#     cmd = request.args.get('cmd')
#
#     if not cmd:
#         return "Nenhum comando informado", 400
#
#     try:
#         result = subprocess.run(
#             cmd,
#             shell=True,
#             capture_output=True,
#             text=True,
#             timeout=10
#         )
#         return f"<pre>{result.stdout}{result.stderr}</pre>"
#
#     except Exception as e:
#         return f"Erro: {str(e)}"
#
# if __name__ == '__main__':
#     app.run(host='0.0.0.0', port=5000, debug=True)
