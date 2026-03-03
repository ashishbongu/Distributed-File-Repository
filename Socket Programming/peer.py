import socket
import cv2
import pickle
import struct
import threading
import pyaudio
import time

# =======================
# CONFIGURATION
# =======================
HOST_IP = "10.0.2.92"       # Your own IPv4 (use ipconfig)
REMOTE_IP = "10.0.11.228"   # Friend’s IPv4
VIDEO_PORT = 9997
AUDIO_PORT = 9998

CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100


# =======================
# VIDEO SERVER (Receiver)
# =======================
def start_video_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST_IP, VIDEO_PORT))
    s.listen(1)
    print(f"[🎥] Video Server listening on {HOST_IP}:{VIDEO_PORT}")
    conn, addr = s.accept()
    print("[🎥] Video Client connected:", addr)

    data = b""
    payload_size = struct.calcsize("Q")

    while True:
        try:
            while len(data) < payload_size:
                packet = conn.recv(4 * 1024)
                if not packet:
                    return
                data += packet
            packed_msg_size = data[:payload_size]
            data = data[payload_size:]
            msg_size = struct.unpack("Q", packed_msg_size)[0]

            while len(data) < msg_size:
                data += conn.recv(4 * 1024)

            frame_data = data[:msg_size]
            data = data[msg_size:]
            frame = pickle.loads(frame_data)
            cv2.imshow("📡 Receiving Video", frame)
            if cv2.waitKey(1) == ord('q'):
                break
        except Exception as e:
            print("[!] Video Server Error:", e)
            break

    conn.close()
    s.close()
    cv2.destroyAllWindows()


# =======================
# VIDEO CLIENT (Sender)
# =======================
def start_video_client():
    while True:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((REMOTE_IP, VIDEO_PORT))
            print(f"[📷] Connected to Video Server {REMOTE_IP}:{VIDEO_PORT}")
            break
        except:
            print("[📷] Waiting for Video Server...")
            time.sleep(2)

    cap = cv2.VideoCapture(0)
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        data = pickle.dumps(frame)
        msg = struct.pack("Q", len(data)) + data
        s.sendall(msg)
        cv2.imshow("📸 Sending Video", frame)
        if cv2.waitKey(1) == ord('q'):
            break
    cap.release()
    s.close()
    cv2.destroyAllWindows()


# =======================
# AUDIO SERVER (Receiver)
# =======================
def start_audio_server():
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE,
                    output=True, frames_per_buffer=CHUNK)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind((HOST_IP, AUDIO_PORT))
    print(f"[🎧] Audio Server listening on {HOST_IP}:{AUDIO_PORT}")

    while True:
        try:
            data, _ = s.recvfrom(CHUNK * 2)
            stream.write(data)
        except Exception as e:
            print("[!] Audio Server Error:", e)
            break

    stream.stop_stream()
    stream.close()
    p.terminate()
    s.close()


# =======================
# AUDIO CLIENT (Sender)
# =======================
def start_audio_client():
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE,
                    input=True, frames_per_buffer=CHUNK)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print(f"[🎙️] Sending audio to {REMOTE_IP}:{AUDIO_PORT}")

    while True:
        try:
            data = stream.read(CHUNK, exception_on_overflow=False)
            s.sendto(data, (REMOTE_IP, AUDIO_PORT))
        except Exception as e:
            print("[!] Audio Client Error:", e)
            break

    stream.stop_stream()
    stream.close()
    p.terminate()
    s.close()


# =======================
# MAIN RUNNER
# =======================
def run_all():
    threads = [
        threading.Thread(target=start_video_server, daemon=True),
        threading.Thread(target=start_audio_server, daemon=True),
        threading.Thread(target=start_video_client, daemon=True),
        threading.Thread(target=start_audio_client, daemon=True)
    ]

    for t in threads:
        t.start()

    print("\n✅ VoIP system running — press 'q' in video window to quit.\n")

    for t in threads:
        t.join()


if __name__ == "__main__":
    print("🎬 Starting VoIP Peer")
    run_all()
