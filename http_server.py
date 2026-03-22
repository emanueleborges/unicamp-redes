import socket

HOST = '0.0.0.0'
PORT = 8080

def handle_request(data):
    """Processa requisição HTTP simples e retorna resposta"""
    lines = data.split('\r\n')
    if lines:
        request_line = lines[0]
        print(f"Requisição: {request_line}")
    
    response_body = "<html><body><h1>Hello from Python HTTP Server!</h1></body></html>"
    response = f"HTTP/1.1 200 OK\r\nContent-Length: {len(response_body)}\r\nContent-Type: text/html\r\n\r\n{response_body}"
    return response.encode()

def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen(5)
    print(f"Servidor HTTP rodando em {HOST}:{PORT}")
    
    while True:
        conn, addr = server_socket.accept()
        data = conn.recv(1024)
        if data:
            response = handle_request(data.decode())
            conn.sendall(response)
        conn.close()

if __name__ == "__main__":
    main()