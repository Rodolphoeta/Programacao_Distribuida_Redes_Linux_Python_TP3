import http.client
import threading
import time

HOST = "127.0.0.1"
PORTA = 8000
TOTAL_REQUISICOES = 10

resultados = []
trava = threading.Lock()


def fazer_requisicao(numero):
    inicio = time.perf_counter()
    try:
        conexao = http.client.HTTPConnection(HOST, PORTA, timeout=10)
        conexao.request("GET", "/health")
        resposta = conexao.getresponse()
        corpo = resposta.read().decode("utf-8").strip()
        status = resposta.status
        conexao.close()
    except OSError as erro:
        status, corpo = None, f"ERRO: {erro}"
    duracao = time.perf_counter() - inicio
    with trava:
        resultados.append((numero, status, corpo, duracao))


print(f"Enviando {TOTAL_REQUISICOES} requisições simultâneas para http://{HOST}:{PORTA}/health\n")

inicio_geral = time.perf_counter()
threads = [threading.Thread(target=fazer_requisicao, args=(n,)) for n in range(1, TOTAL_REQUISICOES + 1)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
tempo_total = time.perf_counter() - inicio_geral

for numero, status, corpo, duracao in sorted(resultados):
    print(f"Requisição {numero:2d} -> HTTP {status} | {duracao:.2f}s | {corpo}")

sucessos = sum(1 for _, status, _, _ in resultados if status == 200)
print("\n=== Resumo ===")
print(f"Respostas bem-sucedidas (200): {sucessos} de {TOTAL_REQUISICOES}")
print(f"Tempo total: {tempo_total:.2f}s")