import socket
import threading
import time

HOST = "127.0.0.1"
PORTA = 8080
ATRASO_PROCESSAMENTO = 2  # segundos simulando um trabalho demorado por cliente

trava = threading.Lock()  # protege os contadores compartilhados entre as threads
trava_saida = threading.Lock()  # evita que logs de threads diferentes se misturem na tela
clientes_ativos = 0
pico_clientes = 0
total_atendidos = 0


def registrar(mensagem):
    with trava_saida:
        print(f"[{time.strftime('%H:%M:%S')}] {mensagem}", flush=True)


def atender_cliente(conexao, endereco):
    global clientes_ativos, pico_clientes, total_atendidos
    nome_thread = threading.current_thread().name

    with trava:
        clientes_ativos += 1
        pico_clientes = max(pico_clientes, clientes_ativos)
        ativos = clientes_ativos
    registrar(f"{nome_thread} | conexão de {endereco[0]}:{endereco[1]} | clientes ativos: {ativos}")

    try:
        with conexao:
            dados = conexao.recv(1024)
            mensagem = dados.decode("utf-8")
            registrar(f"{nome_thread} | recebeu: {mensagem!r}")

            time.sleep(ATRASO_PROCESSAMENTO)

            resposta = f"Servidor respondeu a '{mensagem}' (atendido por {nome_thread})"
            conexao.sendall(resposta.encode("utf-8"))
    finally:
        with trava:
            clientes_ativos -= 1
            total_atendidos += 1
            ativos = clientes_ativos
        registrar(f"{nome_thread} | conexão encerrada | clientes ativos: {ativos}")


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    # Evita o erro "Address already in use" ao reiniciar o servidor
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORTA))
    servidor.listen(10)
    registrar(f"Servidor TCP concorrente ativo em {HOST}:{PORTA} (Ctrl+C para encerrar)")

    numero_cliente = 0
    try:
        while True:
            conexao, endereco = servidor.accept()
            numero_cliente += 1
            thread = threading.Thread(
                target=atender_cliente,
                args=(conexao, endereco),
                name=f"Thread-Cliente-{numero_cliente}",
                daemon=True,
            )
            thread.start()
    except KeyboardInterrupt:
        print()
        registrar("Servidor encerrado.")
        registrar(f"Total de clientes atendidos: {total_atendidos}")
        registrar(f"Pico de clientes simultâneos: {pico_clientes}")