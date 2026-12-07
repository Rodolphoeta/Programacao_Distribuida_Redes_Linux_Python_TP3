import socket

SERVIDOR = ("127.0.0.1", 5000)
TOTAL_MENSAGENS = 10

ids_enviados = []
ids_retornados = []

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cliente:
    cliente.settimeout(2.0)  # espera no máximo 2 segundos por cada resposta

    for numero in range(1, TOTAL_MENSAGENS + 1):
        mensagem = f"{numero}|Mensagem numero {numero}".encode("utf-8")
        cliente.sendto(mensagem, SERVIDOR)
        ids_enviados.append(numero)

        try:
            resposta, origem = cliente.recvfrom(4096)
            id_resposta = int(resposta.decode("utf-8").split("|")[0])
            ids_retornados.append(id_resposta)
            print(f"Enviado ID {numero:2d} -> retornou ID {id_resposta:2d} "
                  f"(de {origem[0]}:{origem[1]}, {len(resposta)} bytes)")
        except socket.timeout:
            print(f"Enviado ID {numero:2d} -> SEM RESPOSTA (timeout)")

perdidos = [n for n in ids_enviados if n not in ids_retornados]
print("\n=== Resumo ===")
print(f"IDs enviados .: {ids_enviados}")
print(f"IDs retornados: {ids_retornados}")
print(f"IDs perdidos .: {perdidos if perdidos else 'nenhum'}")
print(f"Ordem preservada: {'sim' if ids_retornados == sorted(ids_retornados) else 'não'}")