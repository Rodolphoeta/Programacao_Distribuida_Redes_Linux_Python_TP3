import errno
import socket
import time

HOST_LOCAL = "127.0.0.1"
PORTA_ABERTA = 50080   # será aberta por este próprio script (listener temporário)
PORTA_FECHADA = 50081  # nenhum serviço escutando nela
TIMEOUT = 2.0


def interpretar(codigo):
    """Traduz o código de retorno do connect_ex() em um diagnóstico."""
    if codigo == 0:
        return "ABERTA: handshake TCP concluído"
    if codigo == errno.ECONNREFUSED:
        return "FECHADA: o host respondeu com RST (nenhum serviço escutando)"
    if codigo in (errno.EAGAIN, errno.ETIMEDOUT):
        return "SEM RESPOSTA: timeout (porta filtrada por firewall ou host inalcançável)"
    if codigo in (errno.ENETUNREACH, errno.EHOSTUNREACH):
        return "SEM ROTA: rede ou host inalcançável"
    return f"OUTRO ERRO: {errno.errorcode.get(codigo, '?')}"


def testar_porta(descricao, host, porta):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as teste:
        teste.settimeout(TIMEOUT)
        inicio = time.perf_counter()
        codigo = teste.connect_ex((host, porta))
        tempo_ms = (time.perf_counter() - inicio) * 1000

    nome_codigo = errno.errorcode.get(codigo, "?") if codigo != 0 else "OK"
    print(f"{descricao}")
    print(f"  Destino ........: {host}:{porta}")
    print(f"  Código de retorno: {codigo} ({nome_codigo})")
    print(f"  Tempo aproximado: {tempo_ms:.1f} ms")
    print(f"  Diagnóstico ....: {interpretar(codigo)}\n")


# Abre uma porta de verdade para ter um exemplo de "porta aberta"
servidor_temporario = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor_temporario.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
servidor_temporario.bind((HOST_LOCAL, PORTA_ABERTA))
servidor_temporario.listen(5)

print("=== Diagnóstico de conectividade TCP com connect_ex() ===\n")

testar_porta("Teste 1 - porta aberta (listener temporário)", HOST_LOCAL, PORTA_ABERTA)
testar_porta("Teste 2 - porta fechada", HOST_LOCAL, PORTA_FECHADA)
testar_porta("Teste 3 - porta conhecida do sistema: SSH (22)", HOST_LOCAL, 22)
testar_porta("Teste 4 - porta conhecida do sistema: HTTP (80)", HOST_LOCAL, 80)
testar_porta("Teste 5 - host sem resposta (faixa de documentação)", "192.0.2.1", 80)

servidor_temporario.close()
print("=== Fim do diagnóstico ===")