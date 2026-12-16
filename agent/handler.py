import json
import os
import socketserver
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

CURRENT_DIR = Path.cwd()
SOCKET_PATH=os.getenv("SOCKET_PATH", f"{CURRENT_DIR}/encryption-agent.sock")

if os.path.exists(SOCKET_PATH):
    os.remove(SOCKET_PATH)

class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        raw = self.request.recv(4096)
        if not raw:
            return
        try:
            
            data = json.loads(raw)
            if data.get("func") == ("encrypt", "decrypt"):
                return
            if data.get("func") == "check":
                resp = {"status": "ok"}
            else:
                resp = {"error": "Missing 'func' argument."}
        except json.decoder.JSONDecodeError:
            resp = {"error": "Invalid JSON and/or data."}

        self.request.sendall(json.dumps(resp).encode())

if __name__ == "__main__":
    os.makedirs(os.path.dirname(SOCKET_PATH), exist_ok=True)
    with socketserver.UnixStreamServer(SOCKET_PATH, Handler) as server:
        print(f"Listening on {SOCKET_PATH}")
        server.serve_forever()