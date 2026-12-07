import socket
import struct
import os

HOST = "127.0.0.1"
PORTA = 9011
TAMANHO_BLOCO = 4096

DIRETORIO_BASE = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_DESTINO = os.path.join(DIRETORIO_BASE, "arquivo_recebido.txt")


def receber_exato(conn: socket.socket, num_bytes: int) -> bytes:
    """Garante a leitura exata de num_bytes do fluxo TCP."""
    buffer = bytearray()
    while len(buffer) < num_bytes:
        parte = conn.recv(num_bytes - len(buffer))
        if not parte:
            raise ConnectionError("Conexão encerrada antes de receber todos os bytes esperados.")
        buffer.extend(parte)
    return bytes(buffer)


def iniciar_servidor():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORTA))
        srv.listen(1)

        print(f"=== Servidor TCP de Arquivos ===")
        print(f"[ESCUTA] Aguardando conexão em {HOST}:{PORTA}...")

        conn, addr = srv.accept()
        with conn:
            print(f"[CONEXÃO] Cliente conectado a partir de {addr[0]}:{addr[1]}")

            # 1. Recebe o tamanho total do arquivo (8 bytes unsigned long long, network byte order)
            cabecalho_tamanho = receber_exato(conn, 8)
            tamanho_esperado = struct.unpack("!Q", cabecalho_tamanho)[0]
            print(f"[METADADOS] Tamanho total anunciado pelo cliente: {tamanho_esperado} bytes")

            # 2. Recebe o conteúdo em blocos controlados até completar tamanho_esperado
            bytes_recebidos = 0
            blocos = 0

            with open(ARQUIVO_DESTINO, "wb") as f:
                while bytes_recebidos < tamanho_esperado:
                    restante = tamanho_esperado - bytes_recebidos
                    chunk = conn.recv(min(TAMANHO_BLOCO, restante))
                    if not chunk:
                        raise ConnectionError("Transferência interrompida inesperadamente.")
                    f.write(chunk)
                    bytes_recebidos += len(chunk)
                    blocos += 1

            print(f"[RECEBIDO] {bytes_recebidos} bytes gravados em {blocos} blocos.")
            print(f"[SALVO]    Arquivo gravado em: {ARQUIVO_DESTINO}")

            # Envia confirmação final ao cliente antes do fechamento
            conn.sendall(b"TRANSFERENCIA_CONCLUIDA")
            print("[ENCERRADO] Conexão fechada com sucesso.")


if __name__ == "__main__":
    iniciar_servidor()