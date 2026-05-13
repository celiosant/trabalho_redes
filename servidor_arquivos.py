from socket import *
import threading
import os

def handle_connection(client_socket, client_address):
    try:
        # Recebe a linha de comando do cliente
        data = client_socket.recv(1024).decode('utf-8')
        if not data:
            return

        print(f"[{client_address}] Comando recebido: {data}")
        
        partes = data.split()
        if len(partes) < 2:
            client_socket.send("ERRO: Comando invalido. Use 'upload/download nome'".encode())
            return

        comando = partes[0].lower()
        nome_arquivo = partes[1]

        # --- TAREFA A: DOWNLOAD (Servidor envia ao Cliente) ---
        if comando == "download":
            if os.path.exists(nome_arquivo):
                client_socket.send("OK".encode()) # Sinaliza que vai iniciar
                with open(nome_arquivo, "rb") as f:
                    print(f"Enviando {nome_arquivo} para {client_address}...")
                    # sendall garante que todo o conteudo seja enviado
                    client_socket.sendall(f.read())
            else:
                client_socket.send("ERRO: Arquivo inexistente no servidor".encode())

        # --- TAREFA A: UPLOAD (Servidor recebe do Cliente) ---
        elif comando == "upload":
            print(f"Recebendo upload de {client_address}: {nome_arquivo}")
            # Abre o arquivo para escrita binaria
            with open(nome_arquivo, "wb") as f:
                while True:
                    # Recebe os blocos de dados
                    bytes_read = client_socket.recv(4096)
                    if not bytes_read:
                        break
                    f.write(bytes_read)
            print(f"Upload de '{nome_arquivo}' concluido com sucesso.")

        else:
            client_socket.send("ERRO: Comando nao reconhecido".encode())

    except Exception as e:
        print(f"Erro ao tratar cliente {client_address}: {e}")
    finally:
        client_socket.close()
        print(f"Conexao com {client_address} encerrada.")

# --- Configuracao do Servidor ---
serverPort = 61000
serverSocket = socket(AF_INET, SOCK_STREAM)
serverSocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
serverSocket.bind(('0.0.0.0', serverPort))
serverSocket.listen(5)

print(f"Servidor de Arquivos rodando na porta {serverPort}...")

try:
    while True:
        connectionSocket, addr = serverSocket.accept()
        # Cria a thread conforme o requisito (d)
        thread = threading.Thread(target=handle_connection, args=(connectionSocket, addr))
        thread.start()
except KeyboardInterrupt:
    print("\nEncerrando servidor...")
finally:
    serverSocket.close()