"""Proxy entre el agente y Ollama: guarda cada petición (lo que manda el agente antes de la pregunta) y la reenvía.
Uso: python3 espia.py 11435 /root/peticiones   (Ollama en 11434)"""
import http.server, json, sys, time, urllib.request, pathlib
PORT, OUT = int(sys.argv[1]), pathlib.Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
class H(http.server.BaseHTTPRequestHandler):
    def _pasar(self, body=None):
        if body:
            (OUT / f"{time.time():.3f}{self.path.replace('/', '_')}.json").write_bytes(body)
        req = urllib.request.Request("http://127.0.0.1:11434" + self.path, data=body, method=self.command,
                                     headers={k: v for k, v in self.headers.items() if k.lower() in ("content-type", "accept")})
        try:
            r = urllib.request.urlopen(req, timeout=3600); code = r.status
        except urllib.error.HTTPError as e:
            r = e; code = e.code
        self.send_response(code)
        for k, v in r.headers.items():
            if k.lower() not in ("transfer-encoding", "connection", "content-length"): self.send_header(k, v)
        self.send_header("Transfer-Encoding", "chunked"); self.end_headers()
        while chunk := r.read1(65536) if hasattr(r, "read1") else r.read(65536):
            self.wfile.write(b"%x\r\n%s\r\n" % (len(chunk), chunk)); self.wfile.flush()
        self.wfile.write(b"0\r\n\r\n")
    def do_GET(self): self._pasar()
    def do_POST(self): self._pasar(self.rfile.read(int(self.headers.get("Content-Length", 0))))
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
