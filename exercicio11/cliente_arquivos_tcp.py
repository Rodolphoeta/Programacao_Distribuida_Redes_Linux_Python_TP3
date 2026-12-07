import socket
import struct
import os

HOST = "127.0.0.1"
PORTA = 9011
TAMANHO_BLOCO = 4096

DIRETORIO_BASE = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_ORIGEM = os.path.join(DIRETORIO_BASE, "arquivo_origem.txt")


def garantir_arquivo_origem(caminho: str):
    """Cria um arquivo de exemplo (~24 KB) caso não exista no diretório."""
    if not os.path.exists(caminho):
        with open(caminho, "w", encoding="utf-8") as f:
            for i in range(1, 301):
                f.write(
                    f"Linha {i:03d} | Registro de teste de transferência via socket TCP "
                    f"em blocos de {TAMANHO_BLOCO} bytes - Sistemas Distribuídos TP3.\n"
                )


def enviar_arquivo():
    garantir_arquivo_origem(ARQUIVO_ORIGEM)
    tamanho_arquivo = os.path.getsize(ARQUIVO_ORIGEM)

    print("=== Cliente TCP de Arquivos ===")
    print(f"[ORIGEM]   Arquivo: {ARQUIVO_ORIGEM}")
    print(f"[TAMANHO]  Total a transmitir: {tamanho_arquivo} bytes")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cli:
        cli.connect((HOST, PORTA))
        print(f"[CONEXÃO]  Conectado ao servidor {HOST}:{PORTA}")

        # 1. Envia primeiro o tamanho total do arquivo (8 bytes)
        cabecalho_tamanho = struct.pack("!Q", tamanho_arquivo)
        cli.sendall(cabecalho_tamanho)
        print(f"[ENVIO]    Cabeçalho de tamanho ({tamanho_arquivo} bytes) transmitido.")

        # 2. Lê do disco e envia em blocos usando sendall()
        bytes_enviados = 0
        blocos = 0

        with open(ARQUIVO_ORIGEM, "rb") as f:
            while True:
                bloco = f.read(TAMANHO_BLOCO)
                if not bloco:
                    break
                cli.sendall(bloco)
                bytes_enviados += len(bloco)
                blocos += 1
                print(
                    f"[BLOCO {blocos:02d}] Enviados {len(bloco)} bytes "
                    f"({bytes_enviados}/{tamanho_arquivo} bytes)"
                )

        # Aguarda confirmação de recebimento integral pelo servidor
        confirmacao = cli.recv(1024).decode("utf-8")
        print(f"[SERVIDOR] Confirmação: {confirmacao}")
        print("[ENCERRADO] Transferência finalizada e socket fechado.")


if __name__ == "__main__":
    enviar_arquivo()