from http.server import BaseHTTPRequestHandler, HTTPServer
import subprocess, sys, urllib.parse
PY = sys.executable
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        t = (q.get("tipo") or ["contratos"])[0]
        if t == "geral":
            r1 = subprocess.run([PY, "-m", "ruff", "check", "."], capture_output=True, text=True)
            r2 = subprocess.run([PY, "auto_reparo_ceo.py"], capture_output=True, text=True)
            txt = f"=== VERIFICACAO GERAL COMPLETA ===\n{r1.stdout or 'Ruff OK!'}\n{r2.stdout}\n{r2.stderr}"
        elif t == "estatica":
            r1 = subprocess.run([PY, "-m", "ruff", "check", "."], capture_output=True, text=True)
            r2 = subprocess.run([PY, "-m", "bandit", "-q", "-r", "orquestrador_crewai.py", "fabrica_24_agentes.py", "telemetria_preventiva.py", "motores_especializados.py"], capture_output=True, text=True)
            txt = f"=== RUFF ===\n{r1.stdout or 'Zero erros Ruff!'}\n=== BANDIT ===\n{r2.stdout or 'Zero falhas criticas Bandit!'}"
        elif t == "reparo":
            r = subprocess.run([PY, "auto_reparo_ceo.py"], capture_output=True, text=True)
            txt = f"=== AUTO-REPARO CEO + AIDER ===\n{r.stdout}\n{r.stderr}"
        else:
            r = subprocess.run([PY, "-m", "pytest", "-v"], capture_output=True, text=True)
            txt = f"=== CONTRATOS PYTEST ===\n{r.stdout}\n{r.stderr}"
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(txt.encode("utf-8"))
    def log_message(self, *a): pass
if __name__ == "__main__":
    print("Ponte Local de Auditoria do Estudio 4 ativa na porta 8765...")
    HTTPServer(("127.0.0.1", 8765), H).serve_forever()
