"""Load test a local server: python scripts/benchmark.py [requests] [concurrency]"""
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "http://127.0.0.1:8080/api/health"


def hit(_):
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(URL, timeout=5) as r:
            r.read()
    except OSError:
        return None
    return (time.perf_counter() - start) * 1000


total = int(sys.argv[1]) if len(sys.argv) > 1 else 500
workers = int(sys.argv[2]) if len(sys.argv) > 2 else 8
begin = time.perf_counter()
with ThreadPoolExecutor(workers) as pool:
    results = list(pool.map(hit, range(total)))
elapsed = time.perf_counter() - begin
ok = sorted(t for t in results if t is not None)
print(f"ok={len(ok)} failed={total - len(ok)} req/s={len(ok) / elapsed:.0f}")
if ok:
    print(f"p50={ok[len(ok) // 2]:.1f} ms  p95={ok[int(len(ok) * 0.95)]:.1f} ms")
