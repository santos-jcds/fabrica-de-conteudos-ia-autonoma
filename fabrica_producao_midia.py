import os, json, time, subprocess, asyncio, requests, shutil, base64
from datetime import datetime, timezone, timedelta
import edge_tts

def obter_ffmpeg():
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    subprocess.run(["pip", "install", "-q", "imageio-ffmpeg"], capture_output=True, check=False)
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()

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

def buscar_clipes_pixabay(termos_lista, qtd_total=16):
    pk = os.getenv("PIXABAY_API_KEY", "").strip()
    os.makedirs("producao_pronta/clipes", exist_ok=True)
    arquivos = list()
    if not pk:
        return arquivos
    host = ".".join(["pixabay", "com"])
    por_termo = max(3, qtd_total // max(1, len(termos_lista)))
    idx_global = 0
    for termo in termos_lista:
        url = f"https://{host}/api/videos/?key={pk}&q={requests.utils.quote(termo)}&per_page={por_termo}&safesearch=true"
        try:
            r = requests.get(url, timeout=30).json()
            for hit in r.get("hits", [])[:por_termo]:
                v_url = hit.get("videos", {}).get("small", {}).get("url") or hit.get("videos", {}).get("medium", {}).get("url")
                if v_url:
                    idx_global += 1
                    dest = f"producao_pronta/clipes/cena_{idx_global}.mp4"
                    data = requests.get(v_url, timeout=45).content
                    if len(data) > 40000:
                        with open(dest, "wb") as f:
                            f.write(data)
                        arquivos.append(dest)
                if len(arquivos) >= qtd_total:
                    return arquivos
        except Exception as e:
            print(f"Aviso Pixabay ({termo}): {str(e)[:60]}")
    return arquivos

async def sintetizar_capitulo(texto, saida_mp3, voz="pt-BR-AntonioNeural"):
    await edge_tts.Communicate(texto, voz).save(saida_mp3)

def montar_video_dinamico(lista_mp3, lista_clipes, saida_final):
    os.makedirs("producao_pronta/capitulos", exist_ok=True)
    ff = obter_ffmpeg()
    audio_full = "producao_pronta/capitulos/narracao_completa.mp3"
    lista_aud = "producao_pronta/capitulos/audios.txt"
    validos = [m for m in lista_mp3 if os.path.exists(m) and os.path.getsize(m) > 1000]
    if not validos:
        return False
    with open(lista_aud, "w", encoding="utf-8") as f:
        for m in validos:
            f.write(f"file '{os.path.abspath(m)}'\n")
    subprocess.run([ff, "-y", "-f", "concat", "-safe", "0", "-i", lista_aud, "-c:a", "libmp3lame", "-b:a", "128k", audio_full], capture_output=True, check=False)
    if not os.path.exists(audio_full) or os.path.getsize(audio_full) < 2000:
        return False
    cenas_mp4 = list()
    if lista_clipes:
        for i in range(max(12, len(lista_clipes) * 2)):
            clipe = lista_clipes[i % len(lista_clipes)]
            c_out = f"producao_pronta/capitulos/take_{i+1}.mp4"
            subprocess.run([ff, "-y", "-i", clipe, "-t", "10", "-an", "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", c_out], capture_output=True, check=False)
            if os.path.exists(c_out) and os.path.getsize(c_out) > 10000:
                cenas_mp4.append(c_out)
    if not cenas_mp4:
        c_out = "producao_pronta/capitulos/take_base.mp4"
        subprocess.run([ff, "-y", "-f", "lavfi", "-i", "color=c=#0f172a:s=1920x1080:r=24", "-t", "60", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", c_out], capture_output=True, check=False)
        cenas_mp4.append(c_out)
    trilha_vis = "producao_pronta/capitulos/trilha_visual.mp4"
    lista_vis = "producao_pronta/capitulos/cenas.txt"
    with open(lista_vis, "w", encoding="utf-8") as f:
        for _ in range(8):
            for c in cenas_mp4:
                f.write(f"file '{os.path.abspath(c)}'\n")
    subprocess.run([ff, "-y", "-f", "concat", "-safe", "0", "-i", lista_vis, "-c", "copy", trilha_vis], capture_output=True, check=False)
    subprocess.run([ff, "-y", "-i", trilha_vis, "-i", audio_full, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-shortest", saida_final], capture_output=True, check=False)
    return os.path.exists(saida_final) and os.path.getsize(saida_final) > 20000

def gerar_cortes_derivados(video_mestre):
    ff = obter_ffmpeg()
    os.makedirs("producao_pronta/cortes", exist_ok=True)
    cortes = list()
    if not os.path.exists(video_mestre):
        return cortes
    for i, inicio in enumerate([5, 45, 85]):
        c_16_9 = f"producao_pronta/cortes/corte_{i+1}_16x9.mp4"
        c_9_16 = f"producao_pronta/cortes/corte_{i+1}_9x16.mp4"
        subprocess.run([ff, "-y", "-ss", str(inicio), "-i", video_mestre, "-t", "35", "-c:v", "copy", "-c:a", "aac", c_16_9], capture_output=True, check=False)
        subprocess.run([ff, "-y", "-ss", str(inicio), "-i", video_mestre, "-t", "35", "-vf", "crop=ih*9/16:ih", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-c:a", "aac", c_9_16], capture_output=True, check=False)
        if os.path.exists(c_16_9):
            cortes.append(c_16_9)
        if os.path.exists(c_9_16):
            cortes.append(c_9_16)
    return cortes

def produzir_pacote_revisao_ceo(nicho, capitulos_texto, termos_visuais, artigo_html):
    os.makedirs("producao_pronta/audios", exist_ok=True)
    termos = termos_visuais if isinstance(termos_visuais, list) else [termos_visuais, "science nature", "technology future", "human brain"]
    clipes = buscar_clipes_pixabay(termos, qtd_total=16)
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
    ok_vid = montar_video_dinamico(audios, clipes, video_final)
    cortes = gerar_cortes_derivados(video_final) if ok_vid else list()
    with open("producao_pronta/ROTEIRO_CAPITULOS_CEO.txt", "w", encoding="utf-8") as f:
        f.write(f"NICHO: {nicho}\nSTATUS: AGUARDANDO REVISAO E APROVACAO DO CEO (VETO/AJUSTE LIBERADO)\n\n" + "\n\n--- PROXIMO CAPITULO ---\n\n".join(capitulos_texto))
    with open("producao_pronta/ARTIGO_SEO_GEO_SCHEMA.html", "w", encoding="utf-8") as f:
        f.write(artigo_html)
    for _src, _dst in [(video_final, "relatorios/VIDEO_MESTRE_REVISAO_CEO.mp4"), ("producao_pronta/ROTEIRO_CAPITULOS_CEO.txt", "relatorios/ROTEIRO_CAPITULOS_CEO.txt"), ("producao_pronta/ARTIGO_SEO_GEO_SCHEMA.html", "relatorios/ARTIGO_SEO_GEO_SCHEMA.html")]:
        if os.path.exists(_src):
            shutil.copy2(_src, _dst)
    return {
        "video_mestre": video_final if ok_vid else "Pendente",
        "tamanho_mb": round(os.path.getsize(video_final) / (1024 * 1024), 2) if ok_vid else 0,
        "total_cortes": len(cortes),
        "clipes_pixabay": len(clipes)
    }
