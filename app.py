import json, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qsl
import logic

class Handler(BaseHTTPRequestHandler):
    def send(self, body, kind="application/json", code=200):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body if isinstance(body, bytes) else json.dumps(body).encode())

    def do_GET(self):
        url = urlsplit(self.path)
        parts = url.path.strip("/").split("/")
        deals = {str(d["id"]): d for d in logic.deals()}
        try:
            if url.path == "/":
                return self.send((logic.ROOT/"index.html").read_bytes(), "text/html; charset=utf-8")
            if url.path == "/api/deals":
                return self.send(logic.ranked())
            if parts[:2] == ["api", "deal"]:
                return self.send(logic.analyse(deals[parts[2]], dict(parse_qsl(url.query))))
            if parts[0] == "photo":  # only files listed in deal.json are served
                d = deals[parts[1]]
                return self.send((logic.ROOT/"deals"/d["folder"]/d["photos"][int(parts[2])-1]).read_bytes(), "image/jpeg")
        except ValueError as e:
            return self.send({"error": str(e)}, code=400)
        except (KeyError, IndexError):
            pass
        self.send({"error": "Not found"}, code=404)

    def log_message(self, *args): pass

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Open http://127.0.0.1:{port}  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
