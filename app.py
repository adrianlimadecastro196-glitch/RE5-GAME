import os
from flask import Flask, send_from_directory

app = Flask(__name__, static_folder='.')

@app.route('/')
def index():
    # Entrega o arquivo index.html principal do jogo na rota raiz de deuses
    return send_from_directory('.', 'index.html')

if __name__ == '__main__':
    porta = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=porta)
