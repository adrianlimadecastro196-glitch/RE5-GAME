#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RE5 Game - servidor em Python puro (sem Flask, sem dependências).

Funciona com os DOIS jeitos de iniciar no Render:
  python app.py          (servidor próprio, usa a variável PORT)
  gunicorn app:app       (o objeto WSGI 'app' abaixo)

Coloque este arquivo e o index.html na RAIZ do repositório.
Rotas: /  e  /index.html  -> jogo | /health -> {"ok": true}
"""

import json
import os
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

PORT = int(os.environ.get("PORT", "10000"))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CANDIDATOS = [
    os.path.join(BASE_DIR, "index.html"),
    os.path.join(BASE_DIR, "static", "index.html"),
    os.path.join(BASE_DIR, "templates", "index.html"),
    os.path.join(BASE_DIR, "public", "index.html"),
]


def achar_index():
    for caminho in CANDIDATOS:
        if os.path.isfile(caminho):
            return caminho
    return None


def responder(start_response, status, corpo, tipo, metodo):
    cabecalhos = [
        ("Content-Type", tipo),
        ("Content-Length", str(len(corpo))),
        ("Cache-Control", "no-cache"),
        ("X-Content-Type-Options", "nosniff"),
        ("Access-Control-Allow-Origin", "*"),
    ]
    start_response(status, cabecalhos)
    return [b""] if metodo == "HEAD" else [corpo]


def app(environ, start_response):
    metodo = environ.get("REQUEST_METHOD", "GET").upper()
    caminho = environ.get("PATH_INFO", "/") or "/"

    if metodo not in ("GET", "HEAD"):
        return responder(start_response, "405 Method Not Allowed", b"Metodo nao permitido", "text/plain; charset=utf-8", metodo)

    if caminho in ("/", "/index.html"):
        arquivo = achar_index()
        if not arquivo:
            aviso = "index.html nao encontrado na raiz do repositorio.".encode("utf-8")
            return responder(start_response, "500 Internal Server Error", aviso, "text/plain; charset=utf-8", metodo)
        with open(arquivo, "rb") as f:
            return responder(start_response, "200 OK", f.read(), "text/html; charset=utf-8", metodo)

    if caminho == "/health":
        corpo = json.dumps({"ok": True}).encode("utf-8")
        return responder(start_response, "200 OK", corpo, "application/json; charset=utf-8", metodo)

    if caminho == "/favicon.ico":
        start_response("204 No Content", [("Content-Length", "0")])
        return [b""]

    return responder(start_response, "404 Not Found", b"Nao encontrado", "text/plain; charset=utf-8", metodo)


class ServidorThreads(ThreadingMixIn, WSGIServer):
    daemon_threads = True


class HandlerQuieto(WSGIRequestHandler):
    def log_message(self, formato, *args):
        pass


if __name__ == "__main__":
    print("RE5 online na porta %d | index: %s" % (PORT, achar_index()), flush=True)
    try:
        make_server("0.0.0.0", PORT, app, server_class=ServidorThreads, handler_class=HandlerQuieto).serve_forever()
    except KeyboardInterrupt:
        pass
