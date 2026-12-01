import json

# Redes de socket nao entendem string, so bytes
# dados_dict recebe um dicionario, dumps transforma em json
# o encode transforma texto em bytes, e sendall garante que 100% dos bytes
# cheguem no destion
def enviar_json(sock, dados_dict):
    mensagem_json = json.dumps(dados_dict)
    sock.sendall(mensagem_json.encode('utf-8'))

# transforma bytes em json
# dados = sock.recv(4096) le ate 4096 bytes enviados
# decode transforma bytes em texto
def receber_json(sock):
    try:
        dados = sock.recv(4096).decode('utf-8')
        if not dados:
            return None
        return json.loads(dados)
    except (ConnectionResetError, json.JSONDecodeError):
        return None


def catalogo():
    with open("pokedex.json", "r", encoding='utf-8') as a:
        pokemons = json.load(a)

    dicionario = {}
    for p in pokemons:
        dicionario[p["id"]] = p

    return dicionario

    


# ENVIAR :
# dicionário
# → json.dumps()
# → texto JSON
# → encode()
# → bytes
# → sock.sendall()

# RECEBER:
# sock.recv()
# → bytes recebidos
# → decode()
# → texto JSON
# → json.loads()
# → dicionário Python