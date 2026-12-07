import json
import socket
import threading
import time

HOST = "127.0.0.1"
PORTA = 8000
ATRASO_PROCESSAMENTO = 1.0  # segundos simulando um processamento demorado em cada requisição

trava_contadores = threading.Lock()  # protege os contadores compartilhados entre as threads
trava_saida = threading.Lock()       # evita que os logs de threads diferentes se misturem
conexoes_ativas = 0
pico_conexoes = 0
total_atendidas = 0


def registrar(mensagem):
    with trava_saida:
        print(f"[{time.strftime('%H:%M:%S')}] {mensagem}", flush=True)


def montar_resposta(codigo, motivo, tipo_conteudo, corpo, cabecalhos_extras=None):
    """Monta a resposta HTTP/1.1 completa (status line + headers + corpo) em bytes."""
    corpo_bytes = corpo.encode("utf-8")
    linhas = [
        f"HTTP/1.1 {codigo} {motivo}",
        f"Content-Type: {tipo_conteudo}",
        f"Content-Length: {len(corpo_bytes)}",
        "Connection: close",
    ]
    if cabecalhos_extras:
        linhas.extend(cabecalhos_extras)
    cabecalho = "\r\n".join(linhas) + "\r\n\r\n"
    return cabecalho.encode("utf-8") + corpo_bytes


def ler_requisicao(conexao):
    """Lê do socket até receber o fim dos headers (linha em branco)."""
    dados = b""
    while b"\r\n\r\n" not in dados:
        bloco = conexao.recv(1024)
        if not bloco:
            break
        dados += bloco
        if len(dados) > 8192:
            break
    return dados


def tratar_requisicao(requisicao_bruta, nome_thread):
    """Decide a resposta conforme método e caminho. Retorna (resposta, linha_da_requisicao, codigo)."""
    texto = requisicao_bruta.decode("iso-8859-1")
    linha_requisicao = texto.split("\r\n")[0]
    partes = linha_requisicao.split(" ")

    if len(partes) != 3:
        corpo = "400 Bad Request\n"
        return montar_resposta(400, "Bad Request", "text/plain; charset=utf-8", corpo), linha_requisicao, 400

    metodo, caminho, _versao = partes
    caminho = caminho.split("?")[0]

    if metodo != "GET":
        corpo = "405 Method Not Allowed\n"
        resposta = montar_resposta(405, "Method Not Allowed", "text/plain; charset=utf-8",
                                   corpo, ["Allow: GET"])
        return resposta, linha_requisicao, 405

    if caminho == "/":
        corpo = "<html><body><h1>Servidor HTTP concorrente</h1><p>Rota /</p></body></html>\n"
        return montar_resposta(200, "OK", "text/html; charset=utf-8", corpo), linha_requisicao, 200

    if caminho == "/health":
        corpo = json.dumps({"status": "ok", "atendido_por": nome_thread}) + "\n"
        return montar_resposta(200, "OK", "application/json", corpo), linha_requisicao, 200

    corpo = "404 Not Found\n"
    return montar_resposta(404, "Not Found", "text/plain; charset=utf-8", corpo), linha_requisicao, 404


def atender_conexao(conexao, endereco):
    """Executada em uma thread própria para cada conexão aceita."""
    global conexoes_ativas, pico_conexoes, total_atendidas
    nome_thread = threading.current_thread().name

    with trava_contadores:
        conexoes_ativas += 1
        pico_conexoes = max(pico_conexoes, conexoes_ativas)
        ativas = conexoes_ativas
    registrar(f"{nome_thread} | conexão de {endereco[0]}:{endereco[1]} | conexões ativas: {ativas}")

    try:
        with conexao:
            conexao.settimeout(5.0)
            try:
                requisicao = ler_requisicao(conexao)
                time.sleep(ATRASO_PROCESSAMENTO)
                resposta, linha_requisicao, codigo = tratar_requisicao(requisicao, nome_thread)
                conexao.sendall(resposta)
                registrar(f"{nome_thread} | {linha_requisicao} -> {codigo}")
            except socket.timeout:
                registrar(f"{nome_thread} | timeout aguardando a requisição")
            except OSError as erro:
                registrar(f"{nome_thread} | erro de conexão: {erro}")
    finally:
        with trava_contadores:
            conexoes_ativas -= 1
            total_atendidas += 1
            ativas = conexoes_ativas
        registrar(f"{nome_thread} | conexão encerrada | conexões ativas: {ativas}")


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORTA))
    servidor.listen(50)
    registrar(f"Servidor HTTP concorrente ativo em http://{HOST}:{PORTA}/ (Ctrl+C para encerrar)")

    numero_conexao = 0
    try:
        while True:
            conexao, endereco = servidor.accept()
            numero_conexao += 1
            thread = threading.Thread(
                target=atender_conexao,
                args=(conexao, endereco),
                name=f"Thread-Req-{numero_conexao}",
                daemon=True,
            )
            thread.start()
    except KeyboardInterrupt:
        print()
        registrar("Servidor encerrado.")
        registrar(f"Total de conexões atendidas: {total_atendidas}")
        registrar(f"Pico de conexões simultâneas: {pico_conexoes}")