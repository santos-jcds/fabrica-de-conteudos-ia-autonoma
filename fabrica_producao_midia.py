import base64
def salvar_pacote_github():
    tk = os.getenv("GITHUB_TOKEN", "").strip()
    repo = os.getenv("GITHUB_REPOSITORY", "").strip()
    if not tk or not repo:
        return
    host = ".".join(["api", "github", "com"])
    for rel_path in ["producao_pronta/ROTEIRO_CAPITULOS_CEO.txt", "producao_pronta/ARTIGO_SEO_GEO_SCHEMA.html", "producao_pronta/VIDEO_MESTRE_REVISAO_CEO.mp4"]:
        if not os.path.exists(rel_path):
            continue
        url = f"https://{host}/repos/{repo}/contents/{rel_path}"
        sha = None
        try:
            r_get = requests.get(url, headers={"Authorization": f"token {tk}"}, timeout=20)
            if r_get.status_code == 200:
                sha = r_get.json().get("sha")
        except Exception:
            pass
        b64 = base64.b64encode(open(rel_path, "rb").read()).decode()
        payload = {"message": f"Pacote Revisao CEO: {rel_path}", "content": b64}
        if sha:
            payload["sha"] = sha
        requests.put(url, headers={"Authorization": f"token {tk}", "Content-Type": "application/json"}, json=payload, timeout=60)
import shutil
def obter_ffmpeg():
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    subprocess.run(["pip", "install", "-q", "imageio-ffmpeg"], capture_output=True, check=False)
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()
import os, json, time, subprocess, asyncio, requests
from datetime import datetime, timezone, timedelta
import edge_tts

def verificar_lembrete_youtube():
    arq = "ultimo_lembrete_yt.txt"
    hoje = datetime.now(timezone(timedelta(hours=-3))).date()
    mostrar = True
    if os.path.exists(arq):
        try:
            ult = datetime.strptime(open(arq).read().strip(), "%Y-%m-%d").date()
            if (hoje - ult).days < 3:
                mostrar = False
        except Exception:
            pass
    if mostrar:
        with open(arq, "w") as f:
            f.write(hoje.strftime("%Y-%m-%d"))
        return "LEMBRETE OBRIGATORIO (CICLO 3 DIAS): Configurar Brand Accounts (5-8 canais/conta) e Verificacao Avancada por Video/Documento no YouTube (sem chips descartaveis)."
    return ""

def buscar_clipes_pixabay(termo, qtd=6):
    pk = os.getenv("PIXABAY_API_KEY", "").strip()
    os.makedirs("producao_pronta/clipes", exist_ok=True)
    arquivos = list()
    if not pk:
        return arquivos
    host = ".".join(["pixabay", "com"])
    url = f"https://{host}/api/videos/?key={pk}&q={requests.utils.quote(termo)}&per_page={qtd}&safesearch=true"
    try:
        r = requests.get(url, timeout=30).json()
        for i, hit in enumerate(r.get("hits", [])[:qtd]):
            v_url = hit.get("videos", {}).get("medium", {}).get("url") or hit.get("videos", {}).get("small", {}).get("url")
            if v_url:
                dest = f"producao_pronta/clipes/clipe_{i+1}.mp4"
                data = requests.get(v_url, timeout=45).content
                if len(data) > 50000:
                    with open(dest, "wb") as f:
                        f.write(data)
                    arquivos.append(dest)
    except Exception as e:
        print(f"Aviso Pixabay: {str(e)[:70]}")
    return arquivos

async def sintetizar_capitulo(texto, saida_mp3, voz="pt-BR-AntonioNeural"):
    await edge_tts.Communicate(texto, voz).save(saida_mp3)

def renderizar_capitulos_ffmpeg(lista_mp3, lista_clipes, saida_final):
    os.makedirs("producao_pronta/capitulos", exist_ok=True)
    ff = obter_ffmpeg()
    caps_mp4 = list()
    for idx, mp3 in enumerate(lista_mp3):
        if not os.path.exists(mp3) or os.path.getsize(mp3) == 0:
            continue
        cap_out = f"producao_pronta/capitulos/cap_{idx+1}.mp4"
        clipe = lista_clipes[idx % len(lista_clipes)] if lista_clipes else None
        if clipe and os.path.exists(clipe):
            cmd = [ff, "-y", "-stream_loop", "8", "-i", clipe, "-i", mp3, "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-t", "120", cap_out]
        else:
            cmd = [ff, "-y", "-f", "lavfi", "-i", "color=c=#0f172a:s=1280x720:r=24", "-i", mp3, "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", cap_out]
        subprocess.run(cmd, capture_output=True, check=False)
        if os.path.exists(cap_out) and os.path.getsize(cap_out) > 10000:
            caps_mp4.append(cap_out)
    if not caps_mp4:
        return False
    lista_txt = "producao_pronta/capitulos/lista.txt"
    with open(lista_txt, "w", encoding="utf-8") as f:
        for c in caps_mp4:
            f.write(f"file '{os.path.abspath(c)}'\n")
    subprocess.run([ff, "-y", "-f", "concat", "-safe", "0", "-i", lista_txt, "-c", "copy", saida_final], capture_output=True, check=False)
    return os.path.exists(saida_final) and os.path.getsize(saida_final) > 10000

def gerar_cortes_derivados(video_mestre):
    ff = obter_ffmpeg()
    os.makedirs("producao_pronta/cortes", exist_ok=True)
    cortes = list()
    if not os.path.exists(video_mestre):
        return cortes
    for i, inicio in enumerate([0, 45, 90]):
        c_16_9 = f"producao_pronta/cortes/corte_{i+1}_16x9.mp4"
        c_9_16 = f"producao_pronta/cortes/corte_{i+1}_9x16.mp4"
        subprocess.run([ff, "-y", "-ss", str(inicio), "-i", video_mestre, "-t", "35", "-c", "copy", c_16_9], capture_output=True, check=False)
        subprocess.run([ff, "-y", "-ss", str(inicio), "-i", video_mestre, "-t", "35", "-vf", "crop=ih*9/16:ih", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", c_9_16], capture_output=True, check=False)
        if os.path.exists(c_16_9):
            cortes.append(c_16_9)
        if os.path.exists(c_9_16):
            cortes.append(c_9_16)
    return cortes

def produzir_pacote_revisao_ceo(nicho, capitulos_texto, termo_visual, artigo_html):
    os.makedirs("producao_pronta/audios", exist_ok=True)
    clipes = buscar_clipes_pixabay(termo_visual, qtd=6)
    audios = list()
    for i, txt in enumerate(capitulos_texto):
        mp3 = f"producao_pronta/audios/cap_{i+1}.mp3"
        try:
            asyncio.run(sintetizar_capitulo(txt, mp3))
            if os.path.exists(mp3) and os.path.getsize(mp3) > 0:
                audios.append(mp3)
        except Exception as e:
            print(f"Aviso audio cap {i+1}: {str(e)[:60]}")
    video_final = "producao_pronta/VIDEO_MESTRE_REVISAO_CEO.mp4"
    ok_vid = renderizar_capitulos_ffmpeg(audios, clipes, video_final)
    cortes = gerar_cortes_derivados(video_final) if ok_vid else list()
    with open("producao_pronta/ROTEIRO_CAPITULOS_CEO.txt", "w", encoding="utf-8") as f:
        f.write(f"NICHO: {nicho}\nSTATUS: AGUARDANDO REVISAO E APROVACAO DO CEO (VETO/AJUSTE LIBERADO)\n\n" + "\n\n--- PROXIMO CAPITULO ---\n\n".join(capitulos_texto))
    with open("producao_pronta/ARTIGO_SEO_GEO_SCHEMA.html", "w", encoding="utf-8") as f:
        f.write(artigo_html)
    import shutil as _sh
    for _src, _dst in [(video_final, "relatorios/VIDEO_MESTRE_REVISAO_CEO.mp4"), ("producao_pronta/ROTEIRO_CAPITULOS_CEO.txt", "relatorios/ROTEIRO_CAPITULOS_CEO.txt"), ("producao_pronta/ARTIGO_SEO_GEO_SCHEMA.html", "relatorios/ARTIGO_SEO_GEO_SCHEMA.html")]:
        if os.path.exists(_src):
            _sh.copy2(_src, _dst)
    salvar_pacote_github()
    return {
        "video_mestre": video_final if ok_vid else "Pendente",
        "tamanho_mb": round(os.path.getsize(video_final) / (1024 * 1024), 2) if ok_vid else 0,
        "total_cortes": len(cortes),
        "clipes_pixabay": len(clipes)
    }
