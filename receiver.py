import socket
import json
import hashlib
import os

RECEIVE_FOLDER = "received_files/"

def get_file_hash(filepath):
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(4096):
            sha256.update(chunk)
    return sha256.hexdigest()

server = socket.socket()
server.bind(("0.0.0.0", 5000))
server.listen(1)

print("[+] Receiver running... Waiting for file...")

while True:
    conn, addr = server.accept()
    print(f"\n[+] Connection from {addr}")

    # Step 1: Receive metadata length (16 bytes)
    metadata_len = int(conn.recv(16).decode())

    # Step 2: Receive metadata JSON
    metadata_bytes = conn.recv(metadata_len)
    metadata = json.loads(metadata_bytes.decode())

    filename = metadata["filename"]
    sender_hash = metadata["hash"]

    print(f"[+] Receiving file: {filename}")
    print(f"[+] Expected hash: {sender_hash}")

    # Step 3: Receive file data
    filepath = os.path.join(RECEIVE_FOLDER, filename)
    os.makedirs(RECEIVE_FOLDER, exist_ok=True)

    with open(filepath, "wb") as f:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            f.write(data)

    conn.close()

    # Step 4: Verify hash
    receiver_hash = get_file_hash(filepath)
    print(f"[+] Receiver hash: {receiver_hash}")

    if receiver_hash == sender_hash:
        print("✅ INTEGRITY VERIFIED: File NOT tampered.")
    else:
        print("❌ ALERT! File WAS tampered during transfer!")
