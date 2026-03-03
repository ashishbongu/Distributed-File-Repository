import socket, pyaudio

CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_ip = '10.0.11.228'
server_port = 9998

p = pyaudio.PyAudio()
stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)

print("Sending audio...")
while True:
    data = stream.read(CHUNK)
    client_socket.sendto(data, (server_ip, server_port))
