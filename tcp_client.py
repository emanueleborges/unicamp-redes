import socket
import time

HOST = '10.0.1.20'  # IP do servidor (n2)
PORT = 5000

def main():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    print(f"Conectando ao servidor {HOST}:{PORT}...")
    client_socket.connect((HOST, PORT))
    print("Conexão estabelecida.")
    
    messages = ["Mensagem 1", "Mensagem 2", "FIM"]
    
    for msg in messages:
        client_socket.sendall(msg.encode())
        print(f"Enviado: {msg}")
        
        # Aguarda eco
        response = client_socket.recv(1024)
        print(f"Eco recebido: {response.decode()}")
        time.sleep(1)
    
    client_socket.close()
    print("Cliente finalizado.")

if __name__ == "__main__":
    main()