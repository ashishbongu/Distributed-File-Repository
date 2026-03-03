import socket, cv2, pickle, struct

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
host_ip = '10.0.11.228'  # Change this to the server’s IP
port = 9998
client_socket.connect((host_ip, port))

cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret, frame = cap.read()
    data = pickle.dumps(frame)
    message = struct.pack("Q", len(data)) + data
    client_socket.sendall(message)
    cv2.imshow('Sending Video', frame)

    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
client_socket.close()
