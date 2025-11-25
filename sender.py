import socket
import hashlib
import os
import json
import time

SERVER_IP = "127.0.0.1"
SERVER_PORT = 5000

def get_file_hash(filepath):
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(4096):
            sha256.update(chunk)
    return sha256.hexdigest()

def send_file(filename):
    filepath = os.path.join("files_to_send", filename)

    file_hash = get_file_hash(filepath)

    metadata = json.dumps({
        "filename": filename,
        "hash": file_hash
    }).encode()

    metadata_len = f"{len(metadata):016}".encode()  # Always 16 bytes

    s = socket.socket()
    s.connect((SERVER_IP, SERVER_PORT))

    # Send metadata length (16 bytes)
    s.sendall(metadata_len)

    # Send metadata JSON
    s.sendall(metadata)

    print("[+] Sending file slowly in chunks... You can modify it now!")

    # Send file bytes SLOWLY so you can tamper mid-transfer
    with open(filepath, "rb") as f:
        while chunk := f.read(4096):
            s.sendall(chunk)
            time.sleep(10)   # <-- slows down sending to allow tampering

    s.close()
    print(f"[+] File '{filename}' sent successfully with hash: {file_hash}")


if __name__ == "__main__":
    filename = input("Enter filename to send: ")
    send_file(filename)
