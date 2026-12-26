"""Record real server responses for the GitHub Pages demo (docs/samples.js)."""
import json
import socket
import sys
import threading
from pathlib import Path

root = Path(__file__).parent.parent
sys.path.insert(0, str(root))
from rawhttp.app import App  # noqa: E402
from rawhttp.server import Server  # noqa: E402

H = "Host: localhost\r\nConnection: close\r\n"
CASES = [
    ("Normal GET", f"GET /api/health HTTP/1.1\r\n{H}\r\n"),
    ("POST echo", f"POST /api/echo HTTP/1.1\r\n{H}Content-Length: 5\r\n\r\nhello"),
    ("../ attack", f"GET /%2e%2e/README.md HTTP/1.1\r\n{H}\r\n"),
    ("Missing page", f"GET /nope HTTP/1.1\r\n{H}\r\n"),
    ("Wrong method", f"DELETE / HTTP/1.1\r\n{H}\r\n"),
    ("Bad request", "garbage\r\n\r\n"),
    ("Slow client", "GET / HT"),
]

server = Server(App(root / "public"), port=0, timeout=1)
thread = threading.Thread(target=server.serve_forever)
thread.start()
samples = []
for name, raw in CASES:
    with socket.create_connection((server.host, server.port), 5) as s:
        s.sendall(raw.encode())
        reply = b""
        while chunk := s.recv(4096):
            reply += chunk
    samples.append({"name": name, "request": raw, "response": reply.decode()})
server.shutdown()
thread.join()
(root / "docs" / "samples.js").write_text("const SAMPLES = " + json.dumps(samples, indent=1) + ";\n")
