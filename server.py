import socket
import json
from protocolo import enviar_json, receber_json
import random
import copy
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
# AF NET diz que voce vai usar endereço IPv4
# SOCK_STREAM diz que voce vai usar transporte TCP ( conexao segura e confiavel )
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# essa linha obriga o sistema apos encerra o servidor, conseguir roda-lo sem esperar 1 minutos
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

ip_digitado = input("Digite o IP do servidor (Enter para 0.0.0.0): ")
IP = ip_digitado if ip_digitado else "0.0.0.0"

try:
    porta_digitada = input("Digite a porta (Enter para 5000): ")
    PORTA = int(porta_digitada) if porta_digitada else 5000
except ValueError:
    print("Porta inválida! Usando porta padrão 5000.")
    PORTA = 5000
# Bind reserva o ip e porta pro programa
server_socket.bind((IP, PORTA))
# listen() deixa o socket em modo de escuta ativa
server_socket.listen(1)
print(f"Servidor ouvindo em {IP}: {PORTA}")

with open(BASE_DIR / 'pokedex.json', 'r', encoding='utf-8') as f:
    pokedex = json.load(f)


def carregar_hall_da_fama():
    try:
        with open(BASE_DIR / 'hall_da_fama.json', 'r', encoding='utf-8') as f:
            dados = json.load(f)
            return dados if isinstance(dados, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def registrar_vencedor(nome, time):
    hall = carregar_hall_da_fama()
    hall.append({
        "treinador": nome,
        "equipe": [pokemon["nome"] for pokemon in time],
        "data": datetime.now().strftime("%d/%m/%Y %H:%M")
    })
    hall = hall[-10:]
    with open(BASE_DIR / 'hall_da_fama.json', 'w', encoding='utf-8') as f:
        json.dump(hall, f, ensure_ascii=False, indent=2)
    return hall


# .accept é o sistema bloqueante, ele congela a execução do programa
# cliente_socket foi criado aqui e tem como objetivo receber e mandar informações
# para cliente.py. 
# endereco–cliente é um tupla contendo dados de quem conectou em voce (ip_do_clinte, porta_do_cliente)
client_socket, endereco_cliente = server_socket.accept()


print(f"Cliente conectado vindo de: {endereco_cliente}")



mensagem = receber_json(client_socket)
nome_treinador = mensagem.get('treinador', "Ash")
turnos = 0

print(f"O clinete enviou: {mensagem}")

 
resposta = {"status":"OK", "mensagem": "Conectado ao servidor Pokémon", "pokedex": pokedex}
enviar_json(client_socket, resposta)

dados_escolhidos = receber_json(client_socket)

time_jogador = []

ids_jogador = dados_escolhidos["pokemons"]

for id_poke in ids_jogador:
    
    poke_encontrado = next(p for p in pokedex if p["id"] == id_poke)
    
    poke_copia = copy.deepcopy(poke_encontrado)
    poke_copia["hp_atual"] = poke_copia["hp_max"]
    time_jogador.append(poke_copia)

sorteados_cpu = random.sample(pokedex, 3)
time_cpu = []
for p in sorteados_cpu:
    poke_copia = copy.deepcopy(p)
    poke_copia["hp_atual"] = poke_copia["hp_max"]
    time_cpu.append(poke_copia)

ativo_jogador = 0
ativo_cpu = 0

poke_jog = time_jogador[ativo_jogador]
poke_cpu = time_cpu[ativo_cpu]

estado_inicial = {
    "status": "BATALHA_INICIADA",
    "mensagem": "Equipes montadas! A batalha vai começar!",
    "jogador": {
        "nome": poke_jog["nome"],
        "hp_atual": poke_jog["hp_atual"],
        "hp_max": poke_jog["hp_max"],
        "golpes": poke_jog["golpes"]
    },
    "cpu": {
        "nome": poke_cpu["nome"],
        "hp_atual": poke_cpu["hp_atual"],
        "hp_max": poke_cpu["hp_max"]
    }
}

enviar_json(client_socket, estado_inicial)

while True:
    
    acao = receber_json(client_socket)
    if not acao:
        break

    poke_jog = time_jogador[ativo_jogador]
    poke_cpu = time_cpu[ativo_cpu]
    log_turno = ""
    status_atual = "EM_ANDAMENTO"

    
    if acao["acao"] == "ATACAR":
        golpe_jog = poke_jog["golpes"][acao["golpe"] - 1]
        
        if random.randint(1, 100) <= golpe_jog["precisao"]:
            poke_cpu["hp_atual"] -= golpe_jog["dano"]
            if poke_cpu["hp_atual"] < 0:
                poke_cpu["hp_atual"] = 0
            log_turno += f"{poke_jog['nome']} usou {golpe_jog['nome']} e causou {golpe_jog['dano']} de dano! "
        else:
            log_turno += f"{poke_jog['nome']} usou {golpe_jog['nome']} e ERROU! "

    
    if poke_cpu["hp_atual"] == 0:
        log_turno += f"{poke_cpu['nome']} foi derrotado! "
        ativo_cpu += 1
        if ativo_cpu >= len(time_cpu):
            status_atual = "VITORIA"
            log_turno += "Você venceu a batalha!"
        else:
            poke_cpu = time_cpu[ativo_cpu]
            log_turno += f"CPU enviou {poke_cpu['nome']}!"
    else:
        # 4. Se a CPU sobreviveu, ela contra-ataca
        golpe_cpu = random.choice(poke_cpu["golpes"])
        if random.randint(1, 100) <= golpe_cpu["precisao"]:
            poke_jog["hp_atual"] -= golpe_cpu["dano"]
            if poke_jog["hp_atual"] < 0:
                poke_jog["hp_atual"] = 0
            log_turno += f"{poke_cpu['nome']} usou {golpe_cpu['nome']} e causou {golpe_cpu['dano']} de dano! "
        else:
            log_turno += f"{poke_cpu['nome']} usou {golpe_cpu['nome']} e ERROU! "

        
        if poke_jog["hp_atual"] == 0:
            log_turno += f"{poke_jog['nome']} foi derrotado! "
            ativo_jogador += 1
            if ativo_jogador >= len(time_jogador):
                status_atual = "DERROTA"
                log_turno += "Todos os seus Pokémon foram derrotados!"
            else:
                poke_jog = time_jogador[ativo_jogador]
                log_turno += f"Você enviou {poke_jog['nome']}!"

    
    novo_estado = {
        "status": status_atual,
        "mensagem": log_turno,
        "jogador": {
            "nome": poke_jog["nome"],
            "hp_atual": poke_jog["hp_atual"],
            "hp_max": poke_jog["hp_max"],
            "golpes": poke_jog["golpes"]
        },
        "cpu": {
            "nome": poke_cpu["nome"],
            "hp_atual": poke_cpu["hp_atual"],
            "hp_max": poke_cpu["hp_max"]
        }
    }

    if status_atual == "VITORIA":
        novo_estado["hall_da_fama"] = registrar_vencedor(nome_treinador, time_jogador)

    enviar_json(client_socket, novo_estado)

    if status_atual in ["VITORIA", "DERROTA"]:
        break








client_socket.close()
server_socket.close()
