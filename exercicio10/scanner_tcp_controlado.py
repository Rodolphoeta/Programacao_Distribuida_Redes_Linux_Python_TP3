import socket
import time
import errno

HOST = "127.0.0.1"
PORTA_INICIAL = 9000
PORTA_FINAL = 9015
TIMEOUT = 0.2  # 200 ms por porta

# Correlação com serviços desenvolvidos ao longo do TP3
SERVICOS_TP = {
    8000: "Servidor HTTP Básico / Concorrente (Exercícios 05 / 06)",
    8080: "Servidor TCP com Threads (Exercício 03)",
    8443: "Servidor TLS Local Self-Signed (Exercício 08)",
    9009: "Servidor TCP IPv6/IPv4 com Fallback (Exercício 09 - servidor_ipv6.py)",
}


def executar_varredura(host: str, inicio: int, fim: int, timeout: float):
    portas_abertas = []
    total_portas = (fim - inicio) + 1

    print(f"=== Varredura TCP Controlada ({host}) ===")
    print(f"Alvo      : {host}")
    print(f"Intervalo : portas {inicio} a {fim} ({total_portas} portas)")
    print(f"Timeout   : {timeout}s por tentativa\n")

    tempo_inicio = time.perf_counter()

    for porta in range(inicio, fim + 1):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        try:
            codigo = sock.connect_ex((host, porta))
            if codigo == 0:
                servico = SERVICOS_TP.get(porta, "Serviço local não mapeado no TP")
                portas_abertas.append((porta, servico))
                print(f"[ABERTA]  Porta {porta:<5} -> {servico}")
            else:
                nome_erro = errno.errorcode.get(codigo, f"ERR_{codigo}")
                print(f"[FECHADA] Porta {porta:<5} ({nome_erro})")
        except socket.timeout:
            print(f"[TIMEOUT] Porta {porta:<5} (sem resposta em {timeout}s)")
        finally:
            sock.close()

    tempo_total = time.perf_counter() - tempo_inicio

    print("\n=== Resumo da Varredura ===")
    print(f"Portas avaliadas  : {total_portas}")
    print(f"Portas abertas    : {len(portas_abertas)}")
    for porta, servico in portas_abertas:
        print(f"  - {host}:{porta} | Correlação: {servico}")
    print(f"Tempo total aprox.: {tempo_total:.4f} segundos")


if __name__ == "__main__":
    executar_varredura(HOST, PORTA_INICIAL, PORTA_FINAL, TIMEOUT)