import argparse
import json
import os
import ssl
import subprocess
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

INICIO_SERVIDOR = time.monotonic()
DIRETORIO_BASE = os.path.dirname(os.path.abspath(__file__))
CERT_PADRAO = os.path.join(DIRETORIO_BASE, "certificado_tls.pem")
KEY_PADRAO = os.path.join(DIRETORIO_BASE, "chave_privada_tls.pem")


def garantir_certificado_tls(cert_path: str, key_path: str):
    """Gera certificado self-signed local caso ainda não exista."""
    if os.path.exists(cert_path) and os.path.exists(key_path):
        return

    print("[TLS] Gerando certificado self-signed local com OpenSSL...")
    cmd = [
        "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
        "-keyout", key_path,
        "-out", cert_path,
        "-days", "365",
        "-subj", "/CN=localhost/O=TP3-Sistemas-Distribuidos",
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[TLS] Certificado criado em: {cert_path}")


class ServicoHTTPConsolidadoHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _enviar_json(self, status_code: int, payload: dict):
        corpo = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        t0 = time.perf_counter()
        tls_ativo = getattr(self.server, "tls_ativo", False)

        if self.path == "/":
            status = 200
            payload = {
                "servico": "TP3 - Serviço HTTP Consolidado",
                "versao": "1.0.0",
                "transporte": "HTTPS (TLS 1.2+)" if tls_ativo else "HTTP",
                "endpoints_disponiveis": ["/", "/health"],
            }
        elif self.path == "/health":
            status = 200
            uptime = round(time.monotonic() - INICIO_SERVIDOR, 2)
            payload = {
                "status": "healthy",
                "uptime_segundos": uptime,
                "tls_ativo": tls_ativo,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            }
        else:
            status = 404
            payload = {
                "erro": "Endpoint não encontrado",
                "rota_solicitada": self.path,
            }

        self._enviar_json(status, payload)
        latencia_ms = (time.perf_counter() - t0) * 1000
        cliente = f"{self.client_address[0]}:{self.client_address[1]}"
        print(f"[REQ] {cliente} | {self.command} {self.path} -> HTTP {status} ({latencia_ms:.2f} ms)")

    def log_message(self, format, *args):
        # Suprime o log padrão verboso para manter apenas os logs objetivos em [REQ]
        pass


def iniciar_servidor(host: str, porta: int, usar_tls: bool):
    servidor = ThreadingHTTPServer((host, porta), ServicoHTTPConsolidadoHandler)
    servidor.tls_ativo = usar_tls
    esquema = "https" if usar_tls else "http"

    if usar_tls:
        garantir_certificado_tls(CERT_PADRAO, KEY_PADRAO)
        contexto_tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        contexto_tls.load_cert_chain(certfile=CERT_PADRAO, keyfile=KEY_PADRAO)
        servidor.socket = contexto_tls.wrap_socket(servidor.socket, server_side=True)

    print("=== Serviço HTTP Consolidado (Exercício 12) ===")
    print(f"[STATUS] Ativo em {esquema}://{host}:{porta}")
    print(f"[ROTAS]  GET /  |  GET /health")
    print(f"[TLS]    {'Habilitado (certificado local)' if usar_tls else 'Desabilitado (HTTP puro)'}")
    print("Aguardando requisições (Ctrl+C para encerrar)...\n")

    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\n[ENCERRADO] Servidor finalizado pelo usuário.")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Serviço HTTP Consolidado - TP3")
    parser.add_argument("--host", default="127.0.0.1", help="Endereço de escuta (padrão: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=None, help="Porta TCP (padrão: 8012 HTTP / 8443 HTTPS)")
    parser.add_argument("--tls", action="store_true", help="Habilita camada TLS local (HTTPS)")
    args = parser.parse_args()

    porta_escolhida = args.port if args.port is not None else (8443 if args.tls else 8012)
    iniciar_servidor(args.host, porta_escolhida, args.tls)