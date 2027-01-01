from flask import Flask, request
import subprocess

app = Flask(__name__)

@app.route('/exec')
def execute():
    cmd = request.args.get('cmd')   # Entrada do usuário (vulnerável)
    
    if not cmd:
        return "Nenhum comando informado", 400
    
    try:
        # === VULNERÁVEL ===
        result = subprocess.run(
            cmd,                    # String concatenada
            shell=True,             # Permite injection
            capture_output=True,
            text=True,
            timeout=10
        )
        return f"<pre>{result.stdout}{result.stderr}</pre>"
    
    except Exception as e:
        return f"Erro: {str(e)}"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)