import socket

HOST = "127.0.0.1"
PORTA = 5000
TAMANHO_BUFFER = 1024  # máximo de bytes lidos por datagrama em cada recvfrom()

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as servidor:
    servidor.bind((HOST, PORTA))
    print(f"Servidor UDP echo ativo em {HOST}:{PORTA} (buffer de {TAMANHO_BUFFER} bytes)")
    print("Aguardando datagramas... (Ctrl+C para encerrar)\n")

    contador = 0
    try:
        while True:
            dados, endereco = servidor.recvfrom(TAMANHO_BUFFER)
            contador += 1
            ip_origem, porta_origem = endereco
            print(f"[{contador}] IP de origem: {ip_origem} | "
                  f"porta de origem: {porta_origem} | "
                  f"payload recebido: {len(dados)} bytes")
            # Echo: devolve exatamente o que recebeu para quem enviou
            servidor.sendto(dados, endereco)
    except KeyboardInterrupt:
        print(f"\nServidor encerrado. Total de datagramas recebidos: {contador}")