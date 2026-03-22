import socket

HOST = '0.0.0.0'
PORT = 5000

def main():
    # Cria socket UDP (SOCK_DGRAM)
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_socket.bind((HOST, PORT))
    
    print(f"Servidor UDP ouvindo em {HOST}:{PORT}")
    
    while True:
        data, addr = server_socket.recvfrom(1024)
        print(f"Recebido de {addr}: {data.decode()}")
        # UDP também pode responder, mas sem conexão prévia
        server_socket.sendto(data, addr)

if __name__ == "__main__":
    main()