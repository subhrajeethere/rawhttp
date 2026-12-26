"""Routing, static files and server statistics."""
import hashlib
import mimetypes
import threading
import time
from collections import Counter, deque
from pathlib import Path

from .response import Response


class Stats:
    def __init__(self):
        self.lock = threading.Lock()
        self.started = time.time()
        self.statuses = Counter()
        self.times = deque(maxlen=1000)  # recent handling times, ms

    def record(self, status, ms=None):
        with self.lock:
            self.statuses[status] += 1
            if ms is not None:
                self.times.append(ms)

    def snapshot(self):
        with self.lock:
            times = sorted(self.times)

            def pct(p):
                return round(times[int(p * (len(times) - 1))], 2) if times else 0

            return {
                "latency_ms": {"p50": pct(0.5), "p95": pct(0.95)},
                "uptime_seconds": int(time.time() - self.started),
                "total_requests": sum(self.statuses.values()),
                "status_codes": {str(k): v for k, v in self.statuses.items()},
            }


class App:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.stats = Stats()

    def handle(self, request):
        if request.path == "/api/echo":
            if request.method != "POST":
                return Response.error(405, {"Allow": "POST"})
            return Response(200, request.body, "application/octet-stream")
        if request.method not in ("GET", "HEAD"):
            return Response.error(405, {"Allow": "GET, HEAD"})
        if request.path == "/api/health":
            return Response.json({"status": "ok"})
        if request.path == "/api/stats":
            return Response.json(self.stats.snapshot())
        return self.static(request)

    def static(self, request):
        try:
            target = (self.root / request.path.lstrip("/")).resolve()
            if not target.is_relative_to(self.root):
                return Response.error(403)
            if target.is_dir():
                target = (target / "index.html").resolve()
                if not target.is_relative_to(self.root):
                    return Response.error(403)
            if not target.is_file():
                return Response.error(404)
            data = target.read_bytes()
        except (OSError, ValueError):
            return Response.error(404)
        etag = f'"{hashlib.sha256(data).hexdigest()[:16]}"'
        if request.headers.get("if-none-match") == etag:
            return Response(304, headers={"ETag": etag})
        kind = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        return Response(200, data, kind, {"ETag": etag})
