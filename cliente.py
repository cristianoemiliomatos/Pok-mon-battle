import socket 
from protocolo import enviar_json, receber_json
import random

ip_servidor = input("Digite o IP do servidor (Enter para 127.0.0.1)") or "127.0.0.1"
porta_servidor = input("Digite a porta do servidor (Enter para 5000)") or "5000"
nome_treinador = input("Digite seu nome de trienador: ") or "Ash"

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

print(f"Tentando conectar a {ip_servidor}")
client_socket.connect((ip_servidor, int(porta_servidor)))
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

time_escolhido = []

while len(time_escolhido) < 4:
    


client_socket.close()
print("Conexão encerrada")