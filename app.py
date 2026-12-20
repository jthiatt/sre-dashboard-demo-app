"""A tiny web app: GET / says hello (?name=you), GET /healthz says ok, GET /order does pretend work. Port 8080."""
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

import telemetry
from greeting import delay_ms, route


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        with telemetry.span("GET", path, traced=path != "/healthz") as r:  # probes aren't requests anyone made
            time.sleep(delay_ms(self.path) / 1000)
            status, body = route(self.path)
            r.status = status
            data = (body + "\n").encode()
            self.send_response(status)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)


if __name__ == "__main__":
    print("listening on :8080", flush=True)
    ThreadingHTTPServer(("", 8080), Handler).serve_forever()
