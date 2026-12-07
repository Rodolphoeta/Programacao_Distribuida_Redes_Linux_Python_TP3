import json
import socket
import time

HOST = "127.0.0.1"
PORTA = 8000


def montar_resposta(codigo, motivo, tipo_conteudo, corpo, cabecalhos_extras=None):
    """Monta a resposta HTTP/1.1 completa (status line + headers + corpo) em bytes."""
    corpo_bytes = corpo.encode("utf-8")
    linhas = [
        f"HTTP/1.1 {codigo} {motivo}",
        f"Content-Type: {tipo_conteudo}",
        f"Content-Length: {len(corpo_bytes)}",  # tamanho do corpo em BYTES, não em caracteres
        "Connection: close",
    ]
    if cabecalhos_extras:
        linhas.extend(cabecalhos_extras)
    cabecalho = "\r\n".join(linhas) + "\r\n\r\n"  # linha em branco separa headers do corpo
    return cabecalho.encode("utf-8") + corpo_bytes


def ler_requisicao(conexao):
    """Lê do socket até receber o fim dos headers (linha em branco)."""
    dados = b""
    while b"\r\n\r\n" not in dados:
        bloco = conexao.recv(1024)
        if not bloco:
            break
        dados += bloco
        if len(dados) > 8192:  # proteção contra requisições gigantes
            break
    return dados


def tratar_requisicao(requisicao_bruta):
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
        corpo = "<html><body><h1>Servidor HTTP com socket puro</h1><p>Rota /</p></body></html>\n"
        return montar_resposta(200, "OK", "text/html; charset=utf-8", corpo), linha_requisicao, 200

    if caminho == "/health":
        corpo = json.dumps({"status": "ok"}) + "\n"
        return montar_resposta(200, "OK", "application/json", corpo), linha_requisicao, 200

    corpo = "404 Not Found\n"
    return montar_resposta(404, "Not Found", "text/plain; charset=utf-8", corpo), linha_requisicao, 404


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORTA))
    servidor.listen(5)
    print(f"Servidor HTTP/1.1 ativo em http://{HOST}:{PORTA}/ (Ctrl+C para encerrar)\n", flush=True)

    try:
        while True:
            conexao, endereco = servidor.accept()
            # O "with" garante o close() da conexão depois de enviar a resposta
            with conexao:
                conexao.settimeout(5.0)
                try:
                    requisicao = ler_requisicao(conexao)
                    resposta, linha_requisicao, codigo = tratar_requisicao(requisicao)
                    conexao.sendall(resposta)
                    print(f"[{time.strftime('%H:%M:%S')}] {endereco[0]}:{endereco[1]} | "
                          f"{linha_requisicao} -> {codigo} | resposta: {len(resposta)} bytes",
                          flush=True)
                except socket.timeout:
                    print(f"[{time.strftime('%H:%M:%S')}] {endereco[0]}:{endereco[1]} | "
                          f"timeout aguardando a requisição", flush=True)
    except KeyboardInterrupt:
        print("\nServidor encerrado.")