"""Parse raw bytes into an HTTP request."""
import socket
import time
from dataclasses import dataclass
from urllib.parse import unquote, urlsplit

MAX_HEADER = 8 * 1024
MAX_BODY = 1024 * 1024


class HTTPError(Exception):
    def __init__(self, status):
        super().__init__(status)
        self.status = status


@dataclass
class Request:
    method: str
    path: str
    version: str
    headers: dict
    body: bytes = b""

    @property
    def keep_alive(self):
        conn = self.headers.get("connection", "").lower()
        if self.version == "HTTP/1.1":
            return conn != "close"
        return conn == "keep-alive"


def parse_head(head: bytes) -> Request:
    lines = head.decode("iso-8859-1").split("\r\n")
    parts = lines[0].split(" ")
    if len(parts) != 3:
        raise HTTPError(400)
    method, target, version = parts
    if version not in ("HTTP/1.0", "HTTP/1.1"):
        raise HTTPError(505)
    if not target.startswith("/"):
        raise HTTPError(400)
    headers = {}
    for line in lines[1:]:
        name, sep, value = line.partition(":")
        if not sep or not name or name != name.strip():
            raise HTTPError(400)
        name = name.lower()
        if name in headers and name in ("content-length", "host"):
            raise HTTPError(400)
        headers[name] = value.strip()
    if version == "HTTP/1.1" and "host" not in headers:
        raise HTTPError(400)
    return Request(method, unquote(urlsplit("http://x" + target).path), version, headers)


def read_request(conn, buffer: bytearray, timeout: float = 5):
    """Read one request within `timeout` seconds in total.

    Returns None if the client closed the connection. Raises HTTPError(408) if a
    request was started but not finished in time, and socket.timeout if the
    connection was simply idle.
    """
    deadline = time.monotonic() + timeout
    started = bool(buffer)

    def receive():
        nonlocal started
        try:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise socket.timeout
            conn.settimeout(remaining)
            chunk = conn.recv(4096)
        except socket.timeout:
            if started:
                raise HTTPError(408) from None
            raise
        started = started or bool(chunk)
        return chunk

    while b"\r\n\r\n" not in buffer:
        if len(buffer) > MAX_HEADER:
            raise HTTPError(431)
        chunk = receive()
        if not chunk:
            return None
        buffer += chunk
    end = buffer.index(b"\r\n\r\n")
    if end > MAX_HEADER:
        raise HTTPError(431)
    request = parse_head(bytes(buffer[:end]))
    del buffer[:end + 4]

    if "transfer-encoding" in request.headers:
        raise HTTPError(501)
    length = request.headers.get("content-length", "0")
    if not (length.isascii() and length.isdigit()):
        raise HTTPError(400)
    length = int(length)
    if length > MAX_BODY:
        raise HTTPError(413)
    while len(buffer) < length:
        chunk = receive()
        if not chunk:
            return None
        buffer += chunk
    request.body = bytes(buffer[:length])
    del buffer[:length]
    return request
