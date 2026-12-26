import http.client
import select
import socket
import threading
import time
import unittest
from pathlib import Path

from rawhttp.app import App
from rawhttp.server import Server


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).parent.parent / "public"
        cls.server = Server(App(root), port=0, timeout=1)
        cls.thread = threading.Thread(target=cls.server.serve_forever)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()

    def request(self, method, path, **kw):
        c = http.client.HTTPConnection(self.server.host, self.server.port, timeout=3)
        self.addCleanup(c.close)
        c.request(method, path, **kw)
        r = c.getresponse()
        return r, r.read()

    def raw(self, data):
        with socket.create_connection((self.server.host, self.server.port), 3) as s:
            s.sendall(data)
            return s.recv(4096).split(b"\r\n")[0]

    def test_static_and_etag(self):
        r, body = self.request("GET", "/")
        self.assertEqual(r.status, 200)
        self.assertIn(b"rawhttp", body)
        r2, _ = self.request("GET", "/", headers={"If-None-Match": r.getheader("ETag")})
        self.assertEqual(r2.status, 304)

    def test_head_has_no_body(self):
        r, body = self.request("HEAD", "/")
        self.assertEqual((r.status, body), (200, b""))

    def test_echo(self):
        r, body = self.request("POST", "/api/echo", body=b"hello")
        self.assertEqual((r.status, body), (200, b"hello"))

    def test_errors(self):
        self.assertEqual(self.request("GET", "/nope")[0].status, 404)
        self.assertEqual(self.request("DELETE", "/")[0].status, 405)

    def test_path_traversal_blocked(self):
        self.assertEqual(self.request("GET", "/../README.md")[0].status, 403)
        self.assertEqual(self.request("GET", "/%2e%2e/README.md")[0].status, 403)

    def test_bad_requests(self):
        self.assertIn(b"400", self.raw(b"garbage\r\n\r\n"))
        self.assertIn(b"505", self.raw(b"GET / HTTP/3.0\r\n\r\n"))
        self.assertIn(b"431", self.raw(b"GET / HTTP/1.1\r\nX: " + b"a" * 9000))

    def test_slow_client_times_out(self):
        self.assertIn(b"408", self.raw(b"GET / HT"))

    def test_trickling_client_hits_deadline(self):
        with socket.create_connection((self.server.host, self.server.port), 3) as s:
            start = time.monotonic()
            for byte in b"GET / HTTP/1.1\r\n":
                s.sendall(bytes([byte]))
                if select.select([s], [], [], 0.3)[0]:  # server replied
                    break
            self.assertIn(b"408", s.recv(4096))
            self.assertLess(time.monotonic() - start, 2.5)

    def test_stalled_body_times_out(self):
        head = b"POST /api/echo HTTP/1.1\r\nHost: x\r\nContent-Length: 5\r\n\r\n"
        self.assertIn(b"408", self.raw(head))

    def test_keep_alive(self):
        c = http.client.HTTPConnection(self.server.host, self.server.port, timeout=3)
        self.addCleanup(c.close)
        for _ in range(3):
            c.request("GET", "/api/health")
            r = c.getresponse()
            r.read()
            self.assertEqual(r.status, 200)


if __name__ == "__main__":
    unittest.main()
