const SAMPLES = [
 {
  "name": "Normal GET",
  "request": "GET /api/health HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n",
  "response": "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 16\r\nDate: Fri, 25 Dec 2026 19:25:32 GMT\r\nServer: rawhttp/1.0\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n\r\n{\"status\": \"ok\"}"
 },
 {
  "name": "POST echo",
  "request": "POST /api/echo HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\nContent-Length: 5\r\n\r\nhello",
  "response": "HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: 5\r\nDate: Fri, 25 Dec 2026 19:25:32 GMT\r\nServer: rawhttp/1.0\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n\r\nhello"
 },
 {
  "name": "../ attack",
  "request": "GET /%2e%2e/README.md HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n",
  "response": "HTTP/1.1 403 Forbidden\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: 14\r\nDate: Fri, 25 Dec 2026 19:25:32 GMT\r\nServer: rawhttp/1.0\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n\r\n403 Forbidden\n"
 },
 {
  "name": "Missing page",
  "request": "GET /nope HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n",
  "response": "HTTP/1.1 404 Not Found\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: 14\r\nDate: Fri, 25 Dec 2026 19:25:32 GMT\r\nServer: rawhttp/1.0\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n\r\n404 Not Found\n"
 },
 {
  "name": "Wrong method",
  "request": "DELETE / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n",
  "response": "HTTP/1.1 405 Method Not Allowed\r\nContent-Type: text/plain; charset=utf-8\r\nAllow: GET, HEAD\r\nContent-Length: 23\r\nDate: Fri, 25 Dec 2026 19:25:32 GMT\r\nServer: rawhttp/1.0\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n\r\n405 Method Not Allowed\n"
 },
 {
  "name": "Bad request",
  "request": "garbage\r\n\r\n",
  "response": "HTTP/1.1 400 Bad Request\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: 16\r\nDate: Fri, 25 Dec 2026 19:25:32 GMT\r\nServer: rawhttp/1.0\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n\r\n400 Bad Request\n"
 },
 {
  "name": "Slow client",
  "request": "GET / HT",
  "response": "HTTP/1.1 408 Request Timeout\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: 20\r\nDate: Fri, 25 Dec 2026 19:25:33 GMT\r\nServer: rawhttp/1.0\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n\r\n408 Request Timeout\n"
 }
];
