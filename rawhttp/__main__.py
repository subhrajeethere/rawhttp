import argparse
import logging
import os
from pathlib import Path

from .app import App
from .server import Server


def main():
    p = argparse.ArgumentParser(prog="rawhttp", description="HTTP server built on raw sockets")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8080)))
    p.add_argument("--root", default=str(Path(__file__).parent.parent / "public"))
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--log-file", default="server.log")
    args = p.parse_args()
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(args.log_file)])
    server = Server(App(args.root), args.host, args.port, args.workers)
    print(f"Serving on http://{server.host}:{server.port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
