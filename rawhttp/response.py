"""Build HTTP responses."""
import json
from email.utils import formatdate
from http import HTTPStatus


class Response:
    def __init__(self, status=200, body=b"", content_type="text/plain; charset=utf-8", headers=None):
        self.status = status
        self.body = body.encode() if isinstance(body, str) else body
        self.headers = {"Content-Type": content_type, **(headers or {})}

    @classmethod
    def json(cls, data, status=200):
        return cls(status, json.dumps(data), "application/json")

    @classmethod
    def error(cls, status, headers=None):
        text = f"{status} {HTTPStatus(status).phrase}\n"
        return cls(status, text, headers=headers)

    def to_bytes(self, keep_alive=False, head_only=False):
        headers = {
            **self.headers,
            "Content-Length": str(len(self.body)),
            "Date": formatdate(usegmt=True),
            "Server": "rawhttp/1.0",
            "X-Content-Type-Options": "nosniff",
            "Connection": "keep-alive" if keep_alive else "close",
        }
        lines = [f"HTTP/1.1 {self.status} {HTTPStatus(self.status).phrase}"]
        lines += [f"{k}: {v}" for k, v in headers.items()]
        head = ("\r\n".join(lines) + "\r\n\r\n").encode("iso-8859-1")
        return head if head_only else head + self.body
