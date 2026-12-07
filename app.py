import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder=None)
CORS(app)
BASE = os.path.dirname(os.path.abspath(__file__))


@app.get("/")
def home():
    return send_from_directory(BASE, "index.html")


@app.post("/")
def receber():
    msg = (request.form.get("msg") or "").strip()[:300]
    print("telemetria:", msg, flush=True)
    return jsonify({"resposta": "Skynet recebeu: " + msg})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
