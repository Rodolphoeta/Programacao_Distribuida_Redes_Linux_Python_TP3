import socket
import ssl
import time
from pathlib import Path

HOST = "127.0.0.1"
PORTA = 4443
PASTA = Path(__file__).parent
ARQUIVO_CERTIFICADO = PASTA / "certificado.pem"
ARQUIVO_CHAVE = PASTA / "chave_privada.pem"


def registrar(mensagem):
    print(f"[{time.strftime('%H:%M:%S')}] {mensagem}", flush=True)


# Contexto TLS do lado do servidor: carrega o certificado e a chave privada
contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
contexto.load_cert_chain(certfile=ARQUIVO_CERTIFICADO, keyfile=ARQUIVO_CHAVE)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORTA))
    servidor.listen(5)
    registrar(f"Servidor TLS ativo em {HOST}:{PORTA} (Ctrl+C para encerrar)")
    registrar(f"Certificado: {ARQUIVO_CERTIFICADO.name} | Chave: {ARQUIVO_CHAVE.name}")

    try:
        while True:
            conexao, endereco = servidor.accept()
            origem = f"{endereco[0]}:{endereco[1]}"
            try:
                # O handshake TLS acontece aqui, ao "embrulhar" o socket
                with contexto.wrap_socket(conexao, server_side=True) as conexao_tls:
                    versao = conexao_tls.version()
                    cifra = conexao_tls.cipher()[0]
                    registrar(f"{origem} | handshake TLS concluído | {versao} | {cifra}")

                    requisicao = conexao_tls.recv(4096).decode("iso-8859-1")
                    linha_requisicao = requisicao.split("\r\n")[0]
                    registrar(f"{origem} | requisição: {linha_requisicao!r}")

                    corpo = "Ola! Conexao TLS estabelecida com sucesso.\n".encode("utf-8")
                    cabecalho = (
                        "HTTP/1.1 200 OK\r\n"
                        "Content-Type: text/plain; charset=utf-8\r\n"
                        f"Content-Length: {len(corpo)}\r\n"
                        "Connection: close\r\n\r\n"
                    ).encode("utf-8")
                    conexao_tls.sendall(cabecalho + corpo)
                    registrar(f"{origem} | resposta enviada ({len(cabecalho) + len(corpo)} bytes)")
            except ssl.SSLError as erro:
                registrar(f"{origem} | handshake TLS FALHOU: {erro.reason or erro}")
            except OSError as erro:
                registrar(f"{origem} | erro de conexão: {erro}")
            finally:
                conexao.close()
    except KeyboardInterrupt:
        print()
        registrar("Servidor encerrado.")