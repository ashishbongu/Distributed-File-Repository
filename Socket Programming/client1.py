import socket
import threading

server_ip = input("Enter server IP: ")
PORT = 55555

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((server_ip, PORT))

def receive():
    while True:
        try:
            msg = client.recv(1024).decode('utf-8')
            if msg:
                print("\n" + msg)
        except:
            print("Disconnected from server.")
            client.close()
            break

def send():
    while True:
        msg = input()
        client.send(msg.encode('utf-8'))

threading.Thread(target=receive, daemon=True).start()
send()
