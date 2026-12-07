import socket
import select

HOST_V6 = "::1"
HOST_V4 = "127.0.0.1"
PORTA = 9009


def iniciar_servidor():
    sockets_escuta = []

    # 1. Tentativa de bind explícito em IPv6 loopback (::1)
    try:
        sock_v6 = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        sock_v6.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        # Garante que este socket aceite exclusivamente IPv6
        sock_v6.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
        sock_v6.bind((HOST_V6, PORTA))
        sock_v6.listen(5)
        sockets_escuta.append(sock_v6)
        print(f"[OK] Servidor escutando em IPv6 [{HOST_V6}]:{PORTA} (AF_INET6)")
    except OSError as e:
        print(f"[AVISO] Falha ao iniciar socket IPv6 em [{HOST_V6}]:{PORTA} -> {e}")

    # 2. Socket de contingência IPv4 (127.0.0.1) para suportar fallback controlado
    try:
        sock_v4 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock_v4.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock_v4.bind((HOST_V4, PORTA))
        sock_v4.listen(5)
        sockets_escuta.append(sock_v4)
        print(f"[OK] Servidor escutando em IPv4 {HOST_V4}:{PORTA} (AF_INET - Contingência)")
    except OSError as e:
        print(f"[ERRO] Falha ao iniciar socket IPv4 em {HOST_V4}:{PORTA} -> {e}")

    if not sockets_escuta:
        print("[CRÍTICO] Nenhuma pilha de rede disponível. Encerrando.")
        return

    print("\nAguardando conexões (Ctrl+C para encerrar)...\n")

    try:
        while True:
            prontos, _, _ = select.select(sockets_escuta, [], [])
            for srv in prontos:
                conn, addr = srv.accept()
                familia = "AF_INET6 (IPv6)" if srv.family == socket.AF_INET6 else "AF_INET (IPv4)"
                with conn:
                    print(f"[CONEXÃO] Cliente conectado via {familia} | Origem: {addr}")
                    dados = conn.recv(1024)
                    if dados:
                        mensagem = dados.decode("utf-8")
                        print(f"[DADOS] Recebido: '{mensagem}'")
                        resposta = f"ACK via {familia} | Servidor recebeu: {mensagem}"
                        conn.sendall(resposta.encode("utf-8"))
    except KeyboardInterrupt:
        print("\n[ENCERRADO] Servidor finalizado pelo usuário.")
    finally:
        for s in sockets_escuta:
            s.close()


if __name__ == "__main__":
    iniciar_servidor()