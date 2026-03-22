import socket

HOST = '0.0.0.0'  # Escuta em todas as interfaces
PORT = 5000

def main():
    # Cria socket TCP (SOCK_STREAM)
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    print(f"Iniciando servidor TCP em {HOST}:{PORT}")
    server_socket.bind((HOST, PORT))
    server_socket.listen(5)
    
    while True:
        conn, addr = server_socket.accept()
        print(f"Conexão estabelecida com {addr}")
        
        while True:
            data = conn.recv(1024)
            if not data:
                break
            print(f"Recebido: {data.decode()}")
            # Ecoa a mensagem de volta
            conn.sendall(data)
        
        conn.close()
        print(f"Conexão com {addr} encerrada")

if __name__ == "__main__":
    main()