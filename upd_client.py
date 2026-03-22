import socket
import time

HOST = '10.0.1.20'
PORT = 5000

def main():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    messages = ["UDP Msg 1", "UDP Msg 2", "UDP Msg 3"]
    
    for msg in messages:
        client_socket.sendto(msg.encode(), (HOST, PORT))
        print(f"Enviado (UDP): {msg}")
        
        # Tenta receber resposta (pode falhar se perdeu)
        try:
            client_socket.settimeout(1.0)
            response, _ = client_socket.recvfrom(1024)
            print(f"Resposta: {response.decode()}")
        except socket.timeout:
            print("Resposta não recebida (timeout/perda).")
        
        time.sleep(1)
    
    client_socket.close()
    print("Cliente UDP finalizado.")

if __name__ == "__main__":
    main()