import os
from socket import *    # socket
import sys              # sys para argumentos na linha de comando

# Definicao das variaveis
serverName = 'localhost'    # IP do servidor
serverPort = 61000          # porta do servidor

# Se um IP for passado como argumento, ele substitui o valor padrao
if len(sys.argv) > 1:
    serverName = sys.argv[1]

# Criacao do socket TCP
clientSocket = socket(AF_INET, SOCK_STREAM)

# Permite reusar a porta caso fique "presa"
clientSocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)

try:
    clientSocket.connect((serverName, serverPort))
    print(f"Conectado ao servidor {serverName}:{serverPort}")

    while True:
        entrada = input("\nComando (upload/download nome_arquivo) ou 'sair': ").strip()
        
        if entrada.lower() in ["sair", "exit", "quit"]:
            break

        partes = entrada.split()
        if len(partes) != 2:
            print("Formato inválido! Use: comando nome_arquivo")
            continue

        comando, nome_arquivo = partes[0].lower(), partes[1]

        if comando == "upload":
            # Passo 1: Verificar se o arquivo existe antes de avisar o servidor
            if not os.path.exists(nome_arquivo):
                print(f"Erro: O arquivo '{nome_arquivo}' não existe localmente.")
                continue
            
            # Passo 2: Enviar o comando
            clientSocket.send(f"{comando} {nome_arquivo}".encode('utf-8'))
            
            # Passo 3: Enviar o conteúdo do arquivo
            with open(nome_arquivo, "rb") as f:
                print(f"Enviando {nome_arquivo}...")
                clientSocket.sendall(f.read())
            print("Upload concluído.")

        elif comando == "download":
            # Passo 1: Enviar solicitação
            clientSocket.send(f"{comando} {nome_arquivo}".encode('utf-8'))
            
            # Passo 2: Aguardar resposta (Pode ser o conteúdo ou um erro)
            dados = clientSocket.recv(4096)
            
            if dados.startswith(b"ERRO"):
                print(f"Servidor diz: {dados.decode()}")
            else:
                with open(nome_arquivo, "wb") as f:
                    f.write(dados)
                print(f"Download de '{nome_arquivo}' concluído.")
        
        else:
            print("Comando inválido. Use 'upload' ou 'download'.")

except KeyboardInterrupt:
    print("\nCliente encerrado pelo usuario (Ctrl+C).")

except ConnectionRefusedError:
    print(f"Nao foi possivel conectar ao servidor em {serverName}:{serverPort}.")

except ConnectionResetError:
    print("A conexao foi encerrada pelo servidor.")

except Exception as e:
    print(f"Erro durante a comunicacao: {e}")

finally:
    clientSocket.close()
    print("Socket do cliente fechado.")
