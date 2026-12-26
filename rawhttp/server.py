"""TCP server: accepts connections and hands them to a thread pool."""
import logging
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from .request import HTTPError, read_request
from .response import Response

log = logging.getLogger("rawhttp")


class Server:
    def __init__(self, app, host="127.0.0.1", port=8080, workers=16, timeout=5):
        self.app = app
        self.workers = workers
        self.timeout = timeout
        self.stopping = threading.Event()
        self.slots = threading.Semaphore(workers)
        self.sock = socket.create_server((host, port))
        self.sock.settimeout(0.5)
        self.host, self.port = self.sock.getsockname()[:2]

    def serve_forever(self):
        with self.sock, ThreadPoolExecutor(self.workers) as pool:
            while not self.stopping.is_set():
                try:
                    conn, addr = self.sock.accept()
                except socket.timeout:
                    continue
                if not self.slots.acquire(blocking=False):
                    with conn:  # all workers busy: refuse instead of queueing
                        conn.settimeout(1)
                        try:
                            conn.sendall(Response.error(503).to_bytes())
                        except OSError:
                            pass
                    continue
                pool.submit(self.handle_client, conn, addr)

    def shutdown(self):
        self.stopping.set()

    def handle_client(self, conn, addr):
        buffer = bytearray()
        try:
            with conn:
                conn.settimeout(self.timeout)
                for _ in range(100):  # max requests per connection
                    if self.stopping.is_set() or not self.handle_one(conn, addr, buffer):
                        break
        except OSError as exc:
            log.debug("%s connection error: %s", addr[0], exc)
        finally:
            self.slots.release()

    def handle_one(self, conn, addr, buffer):
        request = None
        start = None
        try:
            request = read_request(conn, buffer, self.timeout)
            if request is None:
                return False
            start = time.perf_counter()
            response = self.app.handle(request)
        except HTTPError as exc:
            response = Response.error(exc.status)
        except socket.timeout:
            return False  # idle keep-alive connection
        except Exception:
            log.exception("unhandled error")
            response = Response.error(500)
        keep = bool(request and request.keep_alive and response.status < 500)
        head_only = bool(request and request.method == "HEAD") or response.status == 304
        ms = (time.perf_counter() - start) * 1000 if start else None
        self.app.stats.record(response.status, ms)
        line = f"{request.method} {request.path!r}" if request else "-"
        log.info("%s %s %s", addr[0], line, response.status)
        conn.settimeout(self.timeout)  # reading may have shortened it
        conn.sendall(response.to_bytes(keep, head_only))
        return keep
