# 🖧 Lab 3 – Camada de Transporte: TCP e UDP

> **Disciplina:** Redes de Computadores – IoT & Android Embarcado  
> **Ambiente:** CORE Network Emulator + Python3  
> **Topologia:** `n1 (cliente) ── r1 (roteador) ── n2 (servidor)`

---

## 📋 Índice

1. [Configuração da Topologia](#1-configuração-da-topologia)
2. [Teste de Conectividade (Referência)](#2-teste-de-conectividade-referência)
3. [TCP – Servidor e Cliente](#3-tcp--servidor-e-cliente)
4. [Estados TCP com netstat](#4-estados-tcp-com-netstat)
5. [UDP – Servidor e Cliente](#5-udp--servidor-e-cliente)
6. [Simulação de Latência e Perda](#6-simulação-de-latência-e-perda)
7. [Análise com tcpdump](#7-análise-com-tcpdump)
8. [HTTP sobre TCP (opcional)](#8-http-sobre-tcp-opcional)
9. [Android – Termux](#9-android--termux)
10. [Scripts Python completos](#10-scripts-python-completos)

---

## Endereçamento IP

| Nó | Interface | Endereço IP    | Gateway    | Papel          |
|----|-----------|----------------|------------|----------------|
| n1 | eth0      | 10.0.0.20/24   | 10.0.0.1   | Cliente Python |
| r1 | eth0      | 10.0.0.1/24    | –          | Roteador       |
| r1 | eth1      | 10.0.1.1/24    | –          | Roteador       |
| n2 | eth0      | 10.0.1.20/24   | 10.0.1.1   | Servidor Python|

---

## 1. Configuração da Topologia

### No roteador r1 – ativar encaminhamento de pacotes

```bash
echo 1 > /proc/sys/net/ipv4/ip_forward

# Verificar se foi aplicado
cat /proc/sys/net/ipv4/ip_forward
# saída esperada: 1
```

---

## 2. Teste de Conectividade (Referência)

> Executar em **n1** antes de qualquer teste. Esta é a linha de base.

```bash
# Ping básico – 4 pacotes
ping -c 4 10.0.1.20

# Ping com mais pacotes para medir perda
ping -c 20 10.0.1.20

# Ping com intervalo menor (0.2s entre pacotes)
ping -c 20 -i 0.2 10.0.1.20
```

**O que observar:**
- Latência mínima / média / máxima (campo `rtt min/avg/max`)
- Percentual de perda de pacotes (`packet loss`)
- Consistência entre os valores (desvio padrão `mdev`)

**Resultado esperado (sem delay configurado):**
```
4 packets transmitted, 4 received, 0% packet loss
rtt min/avg/max/mdev = 0.7/0.8/0.9/0.05 ms
```

---

## 3. TCP – Servidor e Cliente

### Terminal 1 – Iniciar servidor TCP em **n2**

```bash
python3 /opt/redes-android/lab2/tcp_server.py
```

> O servidor ficará aguardando conexão na porta **5000**. O cursor ficará parado – isso é normal.

### Terminal 2 – Iniciar cliente TCP em **n1**

```bash
python3 /opt/redes-android/lab2/tcp_client.py
```

### Alternativa – Testar manualmente com netcat (n1)

```bash
# Conectar ao servidor e digitar mensagens manualmente
nc -v 10.0.1.20 5000

# Após conectar, digite qualquer texto e pressione Enter
# O servidor irá responder com eco (a mesma mensagem de volta)
# Para sair: Ctrl+C
```

**O que observar no cliente:**
- Conexão orientada à sessão (handshake ocorre antes de qualquer dado)
- Todas as mensagens chegam na ordem correta
- Todas as respostas são recebidas (eco garantido)
- Latência constante nas respostas

---

## 4. Estados TCP com netstat

> Executar em **n1 e/ou n2** em terminais separados, **antes**, **durante** e **após** a conexão.

```bash
# Listar todas as conexões TCP com PID do processo
netstat -antp

# Filtrar apenas pela porta 5000 (mais limpo)
netstat -antp | grep 5000

# Monitorar em tempo real (atualiza a cada 1 segundo)
watch -n 1 "netstat -antp | grep 5000"

# Ver apenas portas em LISTEN
netstat -antp | grep LISTEN

# Ver conexões ESTABLISHED
netstat -antp | grep ESTABLISHED
```

**Sequência de estados esperada:**

| Momento                        | Estado no Servidor | Estado no Cliente  |
|--------------------------------|--------------------|--------------------|
| Servidor iniciado              | `LISTEN`           | –                  |
| Durante handshake              | `SYN_RECEIVED`     | `SYN_SENT`         |
| Conexão ativa (trocando dados) | `ESTABLISHED`      | `ESTABLISHED`      |
| Após `client.close()`         | `CLOSE_WAIT`       | `FIN_WAIT_1`       |
| Encerrando                     | `LAST_ACK`         | `FIN_WAIT_2`       |
| Após encerramento              | `CLOSED`           | `TIME_WAIT`        |
| Finalizado                     | –                  | `CLOSED`           |

---

## 5. UDP – Servidor e Cliente

### Terminal 1 – Iniciar servidor UDP em **n2**

```bash
python3 /opt/redes-android/lab2/udp_server.py

# Verificar porta UDP aberta (após iniciar o servidor)
netstat -lnup
# UDP não mostra estados de conexão – coluna State fica vazia
```

### Terminal 2 – Iniciar cliente UDP em **n1**

```bash
python3 /opt/redes-android/lab2/udp_client.py
```

**O que observar:**
- Não há handshake – os dados são enviados imediatamente
- O cliente não recebe confirmação de entrega (best-effort)
- Se um pacote for perdido, o cliente não fica sabendo
- O netstat mostra a porta aberta mas sem estado de conexão

**Diferença do netstat UDP vs TCP:**
```bash
# TCP mostra estado:
tcp  0  0  0.0.0.0:5000  0.0.0.0:*  LISTEN  1234/python3

# UDP não tem estado:
udp  0  0  0.0.0.0:5001  0.0.0.0:*          1234/python3
```

---

## 6. Simulação de Latência e Perda

> Configurar no **CORE GUI**: clique no link `r1 ── n2` → **Link Options**

| Parâmetro | Valor      |
|-----------|------------|
| Delay     | 100 ms     |
| Loss      | 10%        |

### Verificar impacto com ping antes de rodar os clientes

```bash
# Em n1 – observar latência com delay configurado
ping -c 10 10.0.1.20
# Latência esperada: ~200ms (100ms ida + 100ms volta)
# Possíveis perdas: ~10% dos pacotes
```

### Rodar cliente TCP (n1) com perda/delay ativo

```bash
python3 /opt/redes-android/lab2/tcp_client.py

# O que observar:
# - Algumas mensagens demoram mais (retransmissão automática)
# - TODAS as mensagens chegam (TCP garante entrega)
# - RTT varia bastante quando há retransmissão
```

### Rodar cliente UDP (n1) com perda/delay ativo

```bash
python3 /opt/redes-android/lab2/udp_client.py

# O que observar no SERVIDOR (n2):
# - Alguns datagramas não chegam (aparecem números faltando)
# - O cliente não sabe quantos foram perdidos
# - Sem retransmissão, sem aviso de erro
```

### Confirmar retransmissões TCP com netstat

```bash
# Monitorar estatísticas TCP do sistema (inclui retransmissões)
netstat -s | grep -i retransmit

# Ou via /proc (mais detalhado)
cat /proc/net/snmp | grep Tcp
```

---

## 7. Análise com tcpdump

> Executar no **roteador r1**, interface **eth1** (lado do servidor).

```bash
# Captura básica TCP e UDP
tcpdump -i eth1 -n tcp or udp

# Com detalhes de flags e sequência
tcpdump -i eth1 -n -v tcp or udp

# Mostrar conteúdo dos pacotes em ASCII
tcpdump -i eth1 -n -A tcp or udp

# Filtrar apenas TCP porta 5000
tcpdump -i eth1 -n tcp port 5000

# Filtrar apenas UDP porta 5001
tcpdump -i eth1 -n udp port 5001

# Salvar captura para análise posterior
tcpdump -i eth1 -n -w /tmp/lab3.pcap tcp or udp

# Ler arquivo salvo
tcpdump -r /tmp/lab3.pcap -n -v
```

**Flags TCP que você verá:**

| Flag    | Significado                          |
|---------|--------------------------------------|
| `[S]`   | SYN – solicitação de conexão         |
| `[S.]`  | SYN-ACK – aceite de conexão          |
| `[.]`   | ACK – confirmação                    |
| `[P.]`  | PSH+ACK – dados sendo enviados       |
| `[F.]`  | FIN+ACK – encerramento de conexão    |
| `[R.]`  | RST – reset (conexão abortada)       |

**Exemplo de saída esperada – Handshake TCP:**
```
# SYN (n1 → n2)
10.0.0.20.52341 > 10.0.1.20.5000: Flags [S], seq 12345, win 65495, length 0

# SYN-ACK (n2 → n1)
10.0.1.20.5000 > 10.0.0.20.52341: Flags [S.], seq 98765, ack 12346, win 65535, length 0

# ACK (n1 → n2) – conexão estabelecida
10.0.0.20.52341 > 10.0.1.20.5000: Flags [.], ack 98766, win 65495, length 0

# PSH+ACK – dados
10.0.0.20.52341 > 10.0.1.20.5000: Flags [P.], seq 1:12, ack 1, length 11

# FIN+ACK – encerramento
10.0.0.20.52341 > 10.0.1.20.5000: Flags [F.], seq 56, ack 56, length 0
```

**Exemplo de saída esperada – UDP:**
```
# Sem flags, sem handshake, sem ACK
10.0.0.20.49123 > 10.0.1.20.5001: UDP, length 11
10.0.0.20.49123 > 10.0.1.20.5001: UDP, length 11
# (pacote perdido – simplesmente não aparece)
10.0.0.20.49123 > 10.0.1.20.5001: UDP, length 11
```

---

## 8. HTTP sobre TCP (opcional)

### Iniciar servidor HTTP em **n2**

```bash
python3 /opt/redes-android/lab2/http_server.py

# Alternativa com Python puro (sem arquivo externo):
python3 -m http.server 8080
```

### Executar cliente HTTP em **n1**

```bash
python3 /opt/redes-android/lab2/http_client.py

# Alternativa com curl:
curl -v http://10.0.1.20:8080/

# Alternativa com wget:
wget -S -O - http://10.0.1.20:8080/
```

### Capturar tráfego HTTP no r1

```bash
# Mostrar requisições HTTP sobre TCP
tcpdump -i eth1 -n -A tcp port 8080

# O que você verá:
# 1. Handshake TCP (SYN, SYN-ACK, ACK)  ← TCP por baixo
# 2. GET / HTTP/1.1 (dados PSH+ACK)     ← HTTP por cima
# 3. HTTP/1.0 200 OK (resposta)         ← HTTP por cima
# 4. FIN, FIN-ACK, ACK (encerramento)  ← TCP por baixo
```

**Conclusão importante:** O HTTP depende 100% do TCP. O `urllib` e frameworks de alto nível são abstrações sobre `socket.SOCK_STREAM` (TCP puro).

---

## 9. Android – Termux

### No Termux – iniciar listener na porta 9000

```bash
nc -l -p 9000
# Cursor fica parado – aguardando conexão (estado LISTEN)
```

### Em outro terminal (adb shell ou segunda sessão Termux)

```bash
# Elevar para root (necessário no Android)
su 0

# Listar portas em escuta com PID
netstat -lntp

# Saída esperada (localizar a porta 9000):
# tcp  0  0  0.0.0.0:9000  0.0.0.0:*  LISTEN  8421/nc

# Identificar o processo pelo PID encontrado (substitua 8421 pelo PID real)
ps -efwww | grep 8421

# Saída esperada:
# root  8421  8350  0 14:45 pts/0  00:00:00  nc -l -p 9000
```

### Conectar ao listener (de outro terminal ou do próprio host)

```bash
# No computador (via adb) ou segundo terminal do Termux:
nc 127.0.0.1 9000

# Ou via rede (substituir pelo IP do Android):
nc 192.168.x.x 9000

# Após conectar, o netstat mostrará ESTABLISHED em vez de LISTEN
netstat -antp | grep 9000
```

**Por que precisa de root no Android?**  
O Android isola processos por UID (sandboxing). Sem root, o `netstat` só exibe processos do próprio usuário, omitindo PID e nome do programa para os demais — proteção de privacidade entre apps.

---

## 10. Scripts Python completos

> Caso os arquivos em `/opt/redes-android/lab2/` não estejam disponíveis, use estes:

### tcp_server.py

```python
import socket

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('', 5000))
server.listen(5)

print("[TCP] Aguardando conexão na porta 5000...")
conn, addr = server.accept()
print(f"[TCP] Conectado: {addr}")

while True:
    data = conn.recv(1024)
    if not data:
        break
    print(f"[TCP] Recebido: {data.decode()}")
    conn.sendall(data)  # eco

conn.close()
server.close()
print("[TCP] Conexão encerrada.")
```

### tcp_client.py

```python
import socket

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(('10.0.1.20', 5000))
print("[TCP] Conectado ao servidor!")

for i in range(5):
    msg = f"Mensagem {i}".encode()
    client.sendall(msg)
    resp = client.recv(1024)
    print(f"[TCP] Eco recebido: {resp.decode()}")

client.close()
print("[TCP] Conexão encerrada.")
```

### udp_server.py

```python
import socket

server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server.bind(('', 5001))
print("[UDP] Aguardando datagramas na porta 5001...")

while True:
    data, addr = server.recvfrom(1024)
    print(f"[UDP] De {addr}: {data.decode()}")
    server.sendto(data, addr)  # eco (best-effort)
```

### udp_client.py

```python
import socket
import time

client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
total = 10

for i in range(total):
    msg = f"Datagrama {i}".encode()
    client.sendto(msg, ('10.0.1.20', 5001))
    print(f"[UDP] Enviado: Datagrama {i}")
    time.sleep(0.1)

print(f"[UDP] {total} datagramas enviados (sem confirmação de entrega)")
client.close()
```

### http_server.py

```python
from http.server import HTTPServer, BaseHTTPRequestHandler

class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"Hello from n2! TCP funciona como base do HTTP."
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print(f"[HTTP] {self.address_string()} → {args[0]}")

server = HTTPServer(('', 8080), SimpleHandler)
print("[HTTP] Servidor na porta 8080...")
server.serve_forever()
```

### http_client.py

```python
import urllib.request

url = 'http://10.0.1.20:8080/'
print(f"[HTTP] GET {url}")

with urllib.request.urlopen(url) as resp:
    print(f"[HTTP] Status: {resp.status}")
    print(f"[HTTP] Body:   {resp.read().decode()}")
```

---

## 📝 Checklist de Respostas para a Atividade

Use este checklist para garantir que documentou tudo:

- [ ] **Ping de referência** – latência e perda anotadas
- [ ] **TCP**: servidor iniciado, cliente conectou, eco recebido
- [ ] **netstat no servidor** – estado LISTEN antes da conexão
- [ ] **netstat no servidor + cliente** – estado ESTABLISHED durante conexão
- [ ] **netstat após encerramento** – TIME_WAIT observado
- [ ] **UDP**: servidor iniciado, datagramas enviados, sem estado no netstat
- [ ] **TCP com delay 100ms + 10% loss** – retransmissão observada, todos chegaram
- [ ] **UDP com delay 100ms + 10% loss** – datagramas perdidos, cliente não soube
- [ ] **tcpdump**: handshake TCP capturado (SYN, SYN-ACK, ACK)
- [ ] **tcpdump**: retransmissão TCP identificada
- [ ] **tcpdump**: datagramas UDP capturados (sem flags/handshake)
- [ ] **HTTP**: GET capturado no tcpdump, TCP usado como base
- [ ] **Android**: porta 9000 em LISTEN, PID identificado via netstat + ps

---

## 🔗 Referências

- [Python `socket` – documentação oficial](https://docs.python.org/3/library/socket.html)
- [RFC 793 – TCP](https://www.rfc-editor.org/rfc/rfc793)
- [RFC 768 – UDP](https://www.rfc-editor.org/rfc/rfc768)
- [tcpdump man page](https://www.tcpdump.org/manpages/tcpdump.1.html)
- [CORE Network Emulator](https://coreemu.github.io/core/)
