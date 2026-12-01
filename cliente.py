import socket 
from protocolo import enviar_json, receber_json, catalogo
import random

ip_servidor = input("Digite o IP do servidor (Enter para 127.0.0.1)") or "127.0.0.1"
porta_servidor = input("Digite a porta do servidor (Enter para 5000)") or "5000"
nome_treinador = input("Digite seu nome de treinador: ") or "Ash"

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

print(f"Tentando conectar a {ip_servidor}")
try:
    client_socket.connect((ip_servidor, int(porta_servidor)))
except (ValueError, ConnectionRefusedError, OSError) as e:
    print(f"Erro ao conectar ao servidor: {e}")
    client_socket.close()
    exit(1)
print("Conectado com sucesso ao servidor")

dados_iniciais = {
    "acao": "CONEXAO",
    "treinador": nome_treinador
}
enviar_json(client_socket,dados_iniciais)
resposta = receber_json(client_socket)
catalogo = resposta["pokedex"]

print("\n=== POKÉMONS DISPONÍVEIS ===")
for poke in catalogo:
    print(f"[{poke['id']}] {poke['nome']}")

print("\n")

ids_validos = {poke["id"] for poke in catalogo}

ids_time = []

while len(ids_time) < 3:
    try:
        pokemon = int(input("Digite o ID do Pokémon que você deseja: "))
    except ValueError:
        print("Digite um número válido.")
        continue

    if pokemon in ids_time:
        print("Esse Pokémon já foi escolhido!")
    elif pokemon not in ids_validos:
        print("ID inválido!")
    else:
        ids_time.append(pokemon)
        print("Pokémon adicionado com sucesso!")


pacote_time = {
    "acao": "ESCOLHA_EQUIPE",
    "pokemons": ids_time
}

enviar_json(client_socket,pacote_time)
estado_batalha = receber_json(client_socket)

while True:
    jog = estado_batalha['jogador']
    cpu = estado_batalha['cpu']
    print("\n==============================")
    print(f"SEU POKÉMON: {jog['nome']} | HP: {jog['hp_atual']}/{jog['hp_max']}")
    print(f"CPU POKÉMON: {cpu['nome']} | HP: {cpu['hp_atual']}/{cpu['hp_max']}")
    print("==============================")

    
    print(f"\nGolpes de {jog['nome']}:")
    for i, golpe in enumerate(jog['golpes'], start=1):
        print(f"[{i}] {golpe['nome']} | Dano: {golpe['dano']} | Precisão: {golpe['precisao']}%")

    while True:
        try:
            golpe_escolhido = int(input("Digite o ID do golpe que você quer usar (1-4): "))
            if 1 <= golpe_escolhido <= 4:
                break
            print("Golpe inválido! Escolha entre 1 e 4.")
        except ValueError:
            print("Digite um número válido.")
    respota_luta = {
        "acao":"ATACAR",
        "golpe":golpe_escolhido
    }
    enviar_json(client_socket, respota_luta)

    estado_batalha = receber_json(client_socket)
    if not estado_batalha:
        print("Conexão com o servidor foi encerrada.")
        break
    print(f"\n>>> {estado_batalha['mensagem']}")

    if estado_batalha["status"] in ["VITORIA", "DERROTA"]:
        print(f"\n[{estado_batalha['status']}] Fim do jogo !")
        if estado_batalha["status"] == "VITORIA":
            print("\n=== HALL DA FAMA ===")
            hall = estado_batalha.get("hall_da_fama", [])
            for posicao, registro in enumerate(reversed(hall), start=1):
                equipe = ", ".join(registro.get("equipe", []))
                print(f"{posicao}. {registro.get('treinador', 'Treinador')} "
                      f"({registro.get('data', 'data desconhecida')}) - {equipe}")
        break    



client_socket.close()
print("Conexão encerrada")
