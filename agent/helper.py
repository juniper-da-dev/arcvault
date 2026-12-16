import os
import socket
from pathlib import Path

CURRENT_DIR = Path.cwd()
socket_path = CURRENT_DIR / 'encryption-agent.sock'

client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)

try:
    client.connect(bytes(socket_path))
except FileNotFoundError:
    error_detail = {"error": "Socket file not found. Ensure the encryption agent is running."}


def send(message: str | bytes | bytearray, bytes_amnt: int=2048):
    if error_detail:
        return error_detail
    try:
        if isinstance(message, str):
            client.sendall(message.encode())
        else:
            client.sendall(message)
        response = client.recv(bytes_amnt).decode()
    finally:
        client.close()

    return response

def check_initialization():
    # pyrefly: ignore[unnecessary-type-conversion]
    return bool(os.path.exists(CURRENT_DIR / '.initialized') or os.path.exists(CURRENT_DIR / 'passphrase.pem'))

def check_agent():
    try:
        client.sendall(b'{"func": "check"}')
        response = client.recv(2048).decode()

        if response == '{"status": "ok"}':
            return "healthy"
        else:
            return "unhealthy"
    except Exception as e:
        if e == "[Errno 107] Transport endpoint is not connected":
            return "unhealthy"
        else:
            return {"error": str(e)} # TODO: Add more specific exception handling

