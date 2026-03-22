import socket

HOST = '10.0.1.20'
PORT = 8080

def main():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))
    
    request = "GET / HTTP/1.1\r\nHost: {}\r\nConnection: close\r\n\r\n".format(HOST)
    client.send(request.encode())
    
    response = client.recv(4096)
    print("Resposta HTTP recebida:")
    print(response.decode())
    
    client.close()

if __name__ == "__main__":
    main()