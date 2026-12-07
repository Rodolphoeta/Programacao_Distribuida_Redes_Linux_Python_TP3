import hashlib
import socket
import ssl
import sys
import time
from pathlib import Path

# O host pode ser passado na linha de comando; o padrão é www.python.org
HOST = sys.argv[1] if len(sys.argv) > 1 else "www.python.org"
PORTA = 443
ARQUIVO_PEM = Path(__file__).parent / f"certificado_{HOST}.pem"


def nome_em_dicionario(nome):
    """Converte o subject/issuer (tuplas aninhadas) em um dicionário simples."""
    return {chave: valor for item in nome for chave, valor in item}


def formatar_fingerprint(dados_der):
    resumo = hashlib.sha256(dados_der).hexdigest().upper()
    return ":".join(resumo[i:i + 2] for i in range(0, len(resumo), 2))


print(f"=== Cliente TLS: conectando a {HOST}:{PORTA} ===\n")

# Contexto padrão: valida a cadeia de certificados e o nome do host
contexto = ssl.create_default_context()

try:
    with socket.create_connection((HOST, PORTA), timeout=10) as conexao_tcp:
        with contexto.wrap_socket(conexao_tcp, server_hostname=HOST) as conexao_tls:
            ip_remoto = conexao_tls.getpeername()[0]
            versao_tls = conexao_tls.version()
            nome_cifra, protocolo_cifra, bits_cifra = conexao_tls.cipher()
            certificado = conexao_tls.getpeercert()
            certificado_der = conexao_tls.getpeercert(binary_form=True)
except ssl.SSLCertVerificationError as erro:
    print(f"Erro de verificação do certificado: {erro}")
    sys.exit(1)
except ssl.SSLError as erro:
    print(f"Erro de TLS/handshake: {erro}")
    sys.exit(1)
except socket.gaierror as erro:
    print(f"Erro de DNS: não foi possível resolver '{HOST}': {erro}")
    sys.exit(1)
except socket.timeout:
    print("Erro: tempo esgotado na conexão")
    sys.exit(1)
except OSError as erro:
    print(f"Erro de conexão: {erro}")
    sys.exit(1)

titular = nome_em_dicionario(certificado.get("subject", ()))
emissor = nome_em_dicionario(certificado.get("issuer", ()))
dominios = [valor for tipo, valor in certificado.get("subjectAltName", ()) if tipo == "DNS"]
dias_restantes = (ssl.cert_time_to_seconds(certificado["notAfter"]) - time.time()) / 86400

print("--- Conexão ---")
print(f"Host / IP remoto ..: {HOST} / {ip_remoto}")
print(f"Verificação .......: cadeia e nome do host validados pelo contexto padrão (OK)")

print("\n--- Protocolo e cifra negociados ---")
print(f"Versão do TLS .....: {versao_tls}")
print(f"Cipher negociado ..: {nome_cifra}")
print(f"Protocolo da cifra : {protocolo_cifra}")
print(f"Tamanho da chave ..: {bits_cifra} bits")

print("\n--- Certificado do servidor ---")
print(f"Titular (CN) ......: {titular.get('commonName')}")
print(f"Organização .......: {titular.get('organizationName', 'não informada')}")
print(f"Emissor (issuer) ..: {emissor.get('commonName')} ({emissor.get('organizationName')})")
print(f"Número de série ...: {certificado.get('serialNumber')}")
print(f"Válido de .........: {certificado.get('notBefore')}")
print(f"Válido até ........: {certificado.get('notAfter')} (faltam {dias_restantes:.0f} dias)")
print(f"Domínios (SAN) ....: {len(dominios)} - exemplos: {', '.join(dominios[:5])}")
print(f"Fingerprint SHA-256: {formatar_fingerprint(certificado_der)}")

print("\n--- Certificado em formato PEM ---")
certificado_pem = ssl.DER_cert_to_PEM_cert(certificado_der)
ARQUIVO_PEM.write_text(certificado_pem, encoding="utf-8")
linhas_pem = certificado_pem.strip().splitlines()
print(f"Obtido da própria conexão TLS (DER convertido para PEM)")
print(f"Arquivo salvo .....: {ARQUIVO_PEM.name} ({ARQUIVO_PEM.stat().st_size} bytes, {len(linhas_pem)} linhas)")
print(f"Primeira linha ....: {linhas_pem[0]}")
print(f"Última linha ......: {linhas_pem[-1]}")

print("\n=== Fim ===")