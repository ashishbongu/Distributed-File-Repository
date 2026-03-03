import socket
import threading

HOST = '0.0.0.0'
PORT = 55555

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

clients = []

def handle(client):
    while True:
        try:
            msg = client.recv(1024)
            if not msg:
                break
            for c in clients:
                if c != client:
                    c.send(msg)
        except:
            clients.remove(client)
            client.close()
            break

print(f"Server started on {HOST}:{PORT}")
while True:
    client, addr = server.accept()
    print(f"Connected with {addr}")
    clients.append(client)
    threading.Thread(target=handle, args=(client,)).start()
