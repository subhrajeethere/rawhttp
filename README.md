# rawhttp

A multithreaded HTTP/1.1 server written from scratch in Python on raw TCP sockets.
No `http.server`, no frameworks, no third-party packages. Needs Python 3.9+.

It is a learning project (a subset of HTTP/1.1), not a production server.



## Features
- Request parsing with header and body size limits
- Thread pool, keep-alive, per-request deadline against slow clients, 503 when all workers are busy
- Static files with path traversal protection and ETag caching (304)
- GET, HEAD, POST; errors 400, 403, 404, 405, 408, 413, 431, 500, 501, 503, 505
- Live dashboard, request logging, tests and CI

## Run
    python -m rawhttp --port 8080

Open http://127.0.0.1:8080. On Linux/macOS use `python3`.

| Route | Method | Purpose |
|---|---|---|
| `/` | GET | Dashboard |
| `/api/health` | GET | Health check |
| `/api/stats` | GET | Uptime and status code counts |
| `/api/echo` | POST | Returns the request body |

## How it works
    TCP accept -> worker thread -> read until CRLFCRLF -> parse
      -> route -> build response -> send -> keep-alive or close

## Test
    python -m unittest discover -v

## Try it
    curl -i http://127.0.0.1:8080/api/health
    curl -i -X POST -d "hello" http://127.0.0.1:8080/api/echo

In Wireshark, capture on the loopback interface with filter `tcp.port == 8080`
to see the handshake, request, response and close.

## Limitations
No HTTPS, chunked request bodies or HTTP/2. Files are read fully into memory.
An idle keep-alive connection holds a worker until it times out.

## Monitoring and load test
`/api/stats` reports status codes and p50/p95 handling time of the last 1000 requests.
With the server running: `python scripts/benchmark.py 500 8`

## Deploy
- **Backend (Render):** New > Blueprint, select this repository (`render.yaml`).
- **Visual demo (GitHub Pages):** Settings > Pages > Deploy from a branch > `main` / `docs`.
- **Docker:** `docker build -t rawhttp . && docker run -p 8080:8080 rawhttp`

You can re-record the demo responses with `python scripts/record.py`.
