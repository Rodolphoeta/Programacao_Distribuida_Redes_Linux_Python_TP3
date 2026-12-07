import socket

# Cada item: (nome da família, valor da família, nome do tipo, valor do tipo)
combinacoes = [
    ("AF_INET", socket.AF_INET, "SOCK_STREAM", socket.SOCK_STREAM),
    ("AF_INET", socket.AF_INET, "SOCK_DGRAM", socket.SOCK_DGRAM),
    ("AF_INET6", socket.AF_INET6, "SOCK_STREAM", socket.SOCK_STREAM),
    ("AF_INET6", socket.AF_INET6, "SOCK_DGRAM", socket.SOCK_DGRAM),
]

print("=== Inventário de sockets (sem conectar) ===")

for numero, (nome_familia, familia, nome_tipo, tipo) in enumerate(combinacoes, start=1):
    protocolo = "TCP" if tipo == socket.SOCK_STREAM else "UDP"
    versao_ip = "IPv4" if familia == socket.AF_INET else "IPv6"

    print(f"\nSocket {numero}: {versao_ip} + {protocolo}")

    # Se o sistema não suportar a família (ex.: IPv6 desabilitado), registra o erro
    # em vez de interromper o script.
    try:
        meu_socket = socket.socket(familia, tipo)
    except OSError as erro:
        print(f"  Falha ao criar o socket: {erro}")
        continue

    print(f"  Família ......: {meu_socket.family.name} (valor {int(meu_socket.family)})")
    print(f"  Tipo .........: {meu_socket.type.name} (valor {int(meu_socket.type)})")
    print(f"  Timeout padrão: {meu_socket.gettimeout()}")

    meu_socket.close()
    print(f"  Encerrado com close() -> descritor = {meu_socket.fileno()}")

print("\n=== Fim do inventário ===")