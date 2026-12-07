import socket
import sys
import time

HOST = "127.0.0.1"
PORTA = 8080

# O identificador do cliente vem da linha de comando (padrão: 1)
identificador = sys.argv[1] if len(sys.argv) > 1 else "1"
mensagem = f"Cliente {identificador}: ola servidor"

inicio = time.time()
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
    cliente.settimeout(10.0)
    cliente.connect((HOST, PORTA))
    porta_local = cliente.getsockname()[1]
    print(f"[Cliente {identificador}] conectado (porta local {porta_local})", flush=True)

    cliente.sendall(mensagem.encode("utf-8"))
    resposta = cliente.recv(1024).decode("utf-8")
    print(f"[Cliente {identificador}] resposta: {resposta}", flush=True)

print(f"[Cliente {identificador}] tempo total: {time.time() - inicio:.2f}s", flush=True)