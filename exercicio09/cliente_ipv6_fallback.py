import socket
import errno

HOST_V6 = "::1"
HOST_V4 = "127.0.0.1"
PORTA = 9009
TIMEOUT = 3.0


def conectar_com_fallback(mensagem: str):
    # Etapa 1: Prioridade explícita para IPv6 (AF_INET6)
    print(f"[1/2] Tentando conexão IPv6 em [{HOST_V6}]:{PORTA} (AF_INET6)...")
    sock_v6 = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
    sock_v6.settimeout(TIMEOUT)

    try:
        sock_v6.connect((HOST_V6, PORTA))
        print(f"[SUCESSO] Conexão estabelecida via IPv6 -> Peer: {sock_v6.getpeername()}")
        sock_v6.sendall(mensagem.encode("utf-8"))
        resposta = sock_v6.recv(1024).decode("utf-8")
        print(f"[RESPOSTA SERVIDOR] {resposta}")
        return
    except (socket.gaierror, socket.timeout, ConnectionRefusedError, OSError) as erro_v6:
        codigo_erro = errno.errorcode.get(erro_v6.errno, "DESCONHECIDO")
        print(f"[FALHA IPv6] Não foi possível conectar em [{HOST_V6}]:{PORTA}.")
        print(f"             Diagnóstico: {codigo_erro} (errno={erro_v6.errno}) - {erro_v6}")
    finally:
        sock_v6.close()

    # Etapa 2: Fallback controlado para IPv4 (AF_INET)
    print(f"\n[2/2] Acionando fallback controlado para IPv4 em {HOST_V4}:{PORTA} (AF_INET)...")
    sock_v4 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock_v4.settimeout(TIMEOUT)

    try:
        sock_v4.connect((HOST_V4, PORTA))
        print(f"[SUCESSO FALLBACK] Conexão estabelecida via IPv4 -> Peer: {sock_v4.getpeername()}")
        sock_v4.sendall(mensagem.encode("utf-8"))
        resposta = sock_v4.recv(1024).decode("utf-8")
        print(f"[RESPOSTA SERVIDOR] {resposta}")
    except OSError as erro_v4:
        print(f"[FALHA CRÍTICA] Fallback IPv4 também falhou: {erro_v4}")
    finally:
        sock_v4.close()


if __name__ == "__main__":
    conectar_com_fallback("Teste de conectividade Exercício 09 - Sistemas Distribuídos")