# Batalha Pokémon via Socket

Projeto de uma batalha Pokémon executada por meio de comunicação TCP entre um servidor e um cliente.

## Autores

- Cristiano Emilio
- Lucas Andrade
- William Wallace

## Sobre o projeto

O sistema permite que um treinador se conecte ao servidor, escolha três Pokémon, enfrente uma equipe controlada pelo computador e selecione golpes durante a batalha.

Ao vencer, o treinador é registrado no Hall da Fama com seu nome, equipe utilizada e data da vitória. O sistema mantém os dez registros mais recentes em `hall_da_fama.json`.

## Estrutura do projeto

| Arquivo | Descrição |
| --- | --- |
| `server.py` | Inicia o servidor, gerencia conexões e executa as batalhas. |
| `cliente.py` | Interface de linha de comando usada pelo treinador. |
| `protocolo.py` | Funções para enviar e receber mensagens JSON pelo socket. |
| `pokedex.json` | Catálogo de Pokémon, atributos e golpes. |
| `hall_da_fama.json` | Registro persistente dos vencedores. |

## Requisitos

- Python 3.10 ou superior
- Dois terminais na mesma máquina ou em máquinas conectadas pela rede

O projeto utiliza apenas bibliotecas padrão do Python.

## Como executar

### 1. Inicie o servidor

No primeiro terminal, dentro da pasta do projeto, execute:

```bash
python3 server.py
```

Informe o IP em que o servidor deve escutar ou pressione `Enter` para usar `0.0.0.0`. Informe também a porta ou pressione `Enter` para usar a porta padrão `5000`.

### 2. Inicie o cliente

No segundo terminal, execute:

```bash
python3 cliente.py
```

Informe o IP do servidor, a porta e o nome do treinador. Para executar localmente, use `127.0.0.1` e a mesma porta configurada no servidor.

### 3. Jogue

Escolha três Pokémon informando seus IDs. Durante a batalha, selecione um dos quatro golpes disponíveis. A partida termina quando todos os Pokémon de um dos times forem derrotados.

Ao vencer, o treinador é incluído automaticamente no Hall da Fama e os registros são exibidos no cliente.

## Comunicação

As mensagens entre cliente e servidor são dicionários convertidos para JSON e transmitidos por uma conexão TCP. O cliente envia ações como `CONEXAO`, `ESCOLHA_EQUIPE` e `ATACAR`. O servidor responde com o catálogo de Pokémon, o estado da batalha e o resultado final.

## Observações

- O servidor atende uma partida por execução.
- Para iniciar uma nova partida, execute o servidor novamente.
- O arquivo `hall_da_fama.json` pode começar vazio; ele será preenchido após a primeira vitória.
- Os arquivos de dados são procurados na pasta do projeto.
