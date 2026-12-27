import base64
import json
import os
import subprocess
import sys
import urllib.request

PY = sys.executable
def restaurar_do_github(arq):
    tk = open(r"C:\fabrica-ia\token_gh.txt", "r", encoding="utf-8").read().strip()
    h, repo = "api." + "github.com", "santos-jcds/fabrica-de-conteudos-ia-autonoma"
    commits = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://{h}/repos/{repo}/commits?path={arq}&per_page=5", headers={"Authorization": "token " + tk})).read().decode())
    for c in commits:
        b = base64.b64decode(json.loads(urllib.request.urlopen(urllib.request.Request(f"https://{h}/repos/{repo}/contents/{arq}?ref={c['sha']}", headers={"Authorization": "token " + tk})).read().decode())["content"])
        if len(b) > 500:
            open(arq, "wb").write(b)
            print(f"[AUTO-REPARO] {arq} restaurado com {len(b)} bytes!")
            return
for arq, min_b in [("fabrica_24_agentes.py", 10000), ("orquestrador_crewai.py", 5000), ("telemetria_preventiva.py", 500)]:
    if not os.path.exists(arq) or os.path.getsize(arq) < min_b:
        restaurar_do_github(arq)
subprocess.run([PY, "-m", "ruff", "check", "--fix", "."], check=False)
res = subprocess.run([PY, "-m", "pytest", "-v"], capture_output=True, text=True)
print(res.stdout)
if res.returncode != 0:
    print("[AUTO-REPARO] Falha detectada no Pytest! Acionando Aider automaticamente...")
    subprocess.run([PY, "-m", "aider", "--model", "gemini/gemini-2.5-flash", "--yes", "--no-browser", "--message", f"Corrija imediatamente este erro detectado pelo Pytest sem quebrar outros arquivos:\n{res.stdout}\n{res.stderr}"], check=False)
