import socket
import json
from protocolo import enviar_json, receber_json
# AF NET diz que voce vai usar endereço IPv4
# SOCK_STREAM diz que voce vai usar transporte TCP ( conexao segura e confiavel )
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# essa linha obriga o sistema apos encerra o servidor, conseguir roda-lo sem esperar 1 minutos
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

ip_digitado = input("Digite o IP do servidor (Enter para 0.0.0.0): ")
IP = ip_digitado if ip_digitado else "0.0.0.0"

porta_digitada = input("Digite a porta (Enter para 5000): ")
PORTA = int(porta_digitada) if porta_digitada else 5000
# Bind reserva o ip e porta pro programa
server_socket.bind((IP, PORTA))
# listen() deixa o socket em modo de escuta ativa
server_socket.listen(1)
print(f"Servidor ouvindo em {IP}: {PORTA}")

with open('pokedex.json', 'r', encoding='utf-8') as f:
    pokedex = json.load(f)


# .accept é o sistema bloqueante, ele congela a execução do programa
# cliente_socket foi criado aqui e tem como objetivo receber e mandar informações
# para cliente.py. 
# endereco–cliente é um tupla contendo dados de quem conectou em voce (ip_do_clinte, porta_do_cliente)
client_socket, endereco_cliente = server_socket.accept()


print(f"Cliente conectado vindo de: {endereco_cliente}")



mensagem = receber_json(client_socket)
print(f"O clinete enviou: {mensagem}")

 
resposta = {"status":"OK", "mensagem": "Conectado ao servidor Pokémon", "pokedex": pokedex}
enviar_json(client_socket, resposta)



client_socket.close()
server_socket.close()