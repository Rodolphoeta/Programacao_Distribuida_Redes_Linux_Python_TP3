import socket
import ssl
from pathlib import Path

HOST = "127.0.0.1"
PORTA = 4443
ARQUIVO_CERTIFICADO = Path(__file__).parent / "certificado.pem"


def consultar(contexto):
    with socket.create_connection((HOST, PORTA), timeout=5) as conexao_tcp:
        with contexto.wrap_socket(conexao_tcp, server_hostname=HOST) as conexao_tls:
            print(f"  Handshake OK | {conexao_tls.version()} | {conexao_tls.cipher()[0]}")
            conexao_tls.sendall(f"GET / HTTP/1.1\r\nHost: {HOST}\r\nConnection: close\r\n\r\n".encode("utf-8"))
            resposta = b""
            while True:
                bloco = conexao_tls.recv(4096)
                if not bloco:
                    break
                resposta += bloco
    texto = resposta.decode("utf-8", errors="ignore")
    print("  Resposta do servidor:")
    for linha in texto.splitlines():
        print(f"    {linha}")


print("=== Teste 1: validação padrão (sem confiar no certificado self-signed) ===")
try:
    consultar(ssl.create_default_context())
except ssl.SSLCertVerificationError as erro:
    print(f"  FALHOU como esperado: {erro.verify_message}")
except OSError as erro:
    print(f"  Falha: {erro}")

print("\n=== Teste 2: confiando explicitamente no certificado.pem ===")
try:
    consultar(ssl.create_default_context(cafile=str(ARQUIVO_CERTIFICADO)))
except OSError as erro:
    print(f"  Falha: {erro}")