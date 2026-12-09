"""Porta de entrada da Vila no Railway.
Escuta em $PORT (publico), exige senha (VILA_SENHA) e repassa tudo para a Vila em 127.0.0.1:4790.
Nao depende do codigo da Vila. Usuario: qualquer um. Senha: VILA_SENHA."""
import base64, hmac, os, sys, http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SENHA = os.environ.get("VILA_SENHA", "")
DEST_HOST, DEST_PORT = "127.0.0.1", int(os.environ.get("VILA_PORTA_INTERNA", "4790"))
PORTA = int(os.environ.get("PORT", "8080"))
if not SENHA:
    sys.exit("Defina VILA_SENHA nas variaveis do Railway.")

SALTAR = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
          "te", "trailers", "transfer-encoding", "upgrade", "host"}

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass

    def _ok(self):
        a = self.headers.get("Authorization", "")
        if a.startswith("Basic "):
            try:
                _, _, s = base64.b64decode(a[6:]).decode().partition(":")
                return hmac.compare_digest(s, SENHA)
            except Exception:
                return False
        return False

    def _negar(self):
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Vila"')
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _repassar(self):
        if self.path == "/saude":           # healthcheck do Railway, sem dados
            self.send_response(200); self.send_header("Content-Length", "2"); self.end_headers()
            self.wfile.write(b"ok"); return
        if not self._ok():
            return self._negar()
        n = int(self.headers.get("Content-Length") or 0)
        corpo = self.rfile.read(n) if n else None
        hs = {k: v for k, v in self.headers.items() if k.lower() not in SALTAR and k.lower() != "authorization"}
        try:
            c = http.client.HTTPConnection(DEST_HOST, DEST_PORT, timeout=300)
            c.request(self.command, self.path, body=corpo, headers=hs)
            r = c.getresponse()
            self.send_response(r.status)
            for k, v in r.getheaders():
                if k.lower() not in SALTAR and k.lower() != "content-length":
                    self.send_header(k, v)
            self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            while True:
                b = r.read(8192)
                if not b: break
                self.wfile.write(b"%x\r\n" % len(b) + b + b"\r\n"); self.wfile.flush()
            self.wfile.write(b"0\r\n\r\n")
            c.close()
        except Exception:
            self.send_response(502); self.send_header("Content-Length", "0"); self.end_headers()

    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = _repassar

ThreadingHTTPServer.daemon_threads = True
print(f"Proxy na porta {PORTA} -> Vila {DEST_PORT}", flush=True)
ThreadingHTTPServer(("0.0.0.0", PORTA), H).serve_forever()
