import socket

SERVIDOR = ("127.0.0.1", 5000)
TAMANHOS = [10, 100, 1000, 1024, 1025, 2000, 8000, 65000, 70000]

print(f"{'Enviado':>9} | {'Recebido':>9} | Resultado")
print("-" * 60)

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cliente:
    cliente.settimeout(2.0)

    for tamanho in TAMANHOS:
        mensagem = b"X" * tamanho
        try:
            cliente.sendto(mensagem, SERVIDOR)
        except OSError as erro:
            print(f"{tamanho:>9} | {'-':>9} | Falha no envio: {erro}")
            continue

        try:
            resposta, _ = cliente.recvfrom(65535)
        except socket.timeout:
            print(f"{tamanho:>9} | {'-':>9} | SEM RESPOSTA (timeout)")
            continue

        if len(resposta) == tamanho:
            situacao = "echo completo"
        else:
            situacao = f"TRUNCADO ({tamanho - len(resposta)} bytes perdidos)"
        print(f"{tamanho:>9} | {len(resposta):>9} | {situacao}")