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

def _baixar_arq(url, dest, min_bytes, hdr):
    try:
        data = requests.get(url, headers=hdr, timeout=25).content
        if len(data) >= min_bytes:
            open(dest, "wb").write(data)
            return True
    except Exception:
        pass
    return False

def buscar_midia_6_fontes(termos_lista, qtd_total=20):
    os.makedirs("producao_pronta/clipes", exist_ok=True)
    midias = list()
    pk = os.getenv("PIXABAY_API_KEY", "").strip()
    hdr = {"User-Agent": "FabricaAutonomaIA/1.0"}
    h_pix = ".".join(["pixabay", "com"])
    h_wiki = ".".join(["commons", "wikimedia", "org"])
    h_open = ".".join(["api", "openverse", "org"])
    h_nasa = ".".join(["images-api", "nasa", "gov"])
    h_artic = ".".join(["api", "artic", "edu"])
    h_iiif = ".".join(["www", "artic", "edu"])
    idx = 0
    for termo in termos_lista:
        q = requests.utils.quote(termo)
        if pk and len(midias) < qtd_total:
            try:
                for hit in requests.get(f"https://{h_pix}/api/videos/?key={pk}&q={q}&per_page=3&safesearch=true", timeout=20).json().get("hits", [])[:3]:
                    v_url = hit.get("videos", {}).get("small", {}).get("url") or hit.get("videos", {}).get("medium", {}).get("url")
                    tags = hit.get("tags", "")
                    if v_url and _baixar_arq(v_url, f"producao_pronta/clipes/m_{idx+1}.mp4", 35000, hdr):
                        idx += 1
                        midias.append({"path": f"producao_pronta/clipes/m_{idx}.mp4", "titulo": str(termo), "tags": str(tags), "fonte": "pixabay-video", "termo": str(termo)})
            except Exception:
                pass
        if pk and len(midias) < qtd_total:
            try:
                for hit in requests.get(f"https://{h_pix}/api/?key={pk}&q={q}&image_type=photo&per_page=3&safesearch=true", timeout=20).json().get("hits", [])[:3]:
                    i_url = hit.get("largeImageURL") or hit.get("webformatURL")
                    tags = hit.get("tags", "")
                    if i_url and _baixar_arq(i_url, f"producao_pronta/clipes/m_{idx+1}.jpg", 15000, hdr):
                        idx += 1
                        midias.append({"path": f"producao_pronta/clipes/m_{idx}.jpg", "titulo": str(termo), "tags": str(tags), "fonte": "pixabay-image", "termo": str(termo)})
            except Exception:
                pass
        if len(midias) < qtd_total:
            try:
                for res in requests.get(f"https://{h_open}/v1/images/?q={q}&page_size=3", headers=hdr, timeout=20).json().get("results", [])[:3]:
                    i_url = res.get("url", "")
                    tit = res.get("title", "")
                    if i_url and _baixar_arq(i_url, f"producao_pronta/clipes/m_{idx+1}.jpg", 15000, hdr):
                        idx += 1
                        midias.append({"path": f"producao_pronta/clipes/m_{idx}.jpg", "titulo": str(tit or termo), "tags": str(termo), "fonte": "openverse", "termo": str(termo)})
            except Exception:
                pass
        if len(midias) < qtd_total:
            try:
                pages = requests.get(f"https://{h_wiki}/w/api.php?action=query&generator=search&gsrsearch=filetype:bitmap+{q}&gsrlimit=3&prop=imageinfo&iiprop=url&format=json", headers=hdr, timeout=20).json().get("query", {}).get("pages", {})
                for p_val in pages.values():
                    i_url = p_val.get("imageinfo", [{}])[0].get("url", "")
                    tit = p_val.get("title", "")
                    if i_url and any(i_url.lower().endswith(ext) for ext in [".jpg", ".jpeg", ".png"]) and _baixar_arq(i_url, f"producao_pronta/clipes/m_{idx+1}.jpg", 15000, hdr):
                        idx += 1
                        midias.append({"path": f"producao_pronta/clipes/m_{idx}.jpg", "titulo": str(tit or termo), "tags": str(termo), "fonte": "wikimedia", "termo": str(termo)})
            except Exception:
                pass
        if len(midias) < qtd_total:
            try:
                for item in requests.get(f"https://{h_nasa}/search?q={q}&media_type=image", headers=hdr, timeout=15).json().get("collection", {}).get("items", [])[:2]:
                    links = item.get("links", [])
                    dat = item.get("data", [{}])
                    tit = dat[0].get("title", "") if dat else ""
                    if links and links[0].get("href") and _baixar_arq(links[0]["href"], f"producao_pronta/clipes/m_{idx+1}.jpg", 15000, hdr):
                        idx += 1
                        midias.append({"path": f"producao_pronta/clipes/m_{idx}.jpg", "titulo": str(tit or termo), "tags": str(termo), "fonte": "nasa", "termo": str(termo)})
            except Exception:
                pass
        if len(midias) < qtd_total:
            try:
                for item in requests.get(f"https://{h_artic}/api/v1/artworks/search?q={q}&limit=2&fields=image_id,title", headers=hdr, timeout=15).json().get("data", [])[:2]:
                    img_id = item.get("image_id")
                    tit = item.get("title", "")
                    if img_id and _baixar_arq(f"https://{h_iiif}/iiif/2/{img_id}/full/843,/0/default.jpg", f"producao_pronta/clipes/m_{idx+1}.jpg", 15000, hdr):
                        idx += 1
                        midias.append({"path": f"producao_pronta/clipes/m_{idx}.jpg", "titulo": str(tit or termo), "tags": str(termo), "fonte": "artic", "termo": str(termo)})
            except Exception:
                pass
    return midias

import re as _re_tts

def limpar_texto_narracao(t):
    if not t:
        return ""
    t = _re_tts.sub(r'https?://\S+', '', t)
    t = _re_tts.sub(r'[*#_`~\[\]<>|]+', ' ', t)
    t = _re_tts.sub(r'["“”\'‘’]+', '', t)
    t = _re_tts.sub(r'\s+', ' ', t).strip()
    return t


def resolver_voz_e_idade(voz_selecionada):
    v = (voz_selecionada or "").strip()
    if "|" in v:
        partes = v.split("|")
        if len(partes) >= 3:
            return partes[0].strip(), partes[1].strip(), partes[2].strip()
    if v.endswith("Neural"):
        return v, "-4Hz", "-4%"
    partes = v.split("-")
    if len(partes) >= 4:
        idioma = partes[0] + "-" + partes[1]
        genero = partes[2].lower()
        idade = partes[3].lower()
        vozes = {
            "pt-BR": {"homem": "pt-BR-AntonioNeural", "mulher": "pt-BR-FranciscaNeural"},
            "pt-PT": {"homem": "pt-PT-DuarteNeural", "mulher": "pt-PT-RaquelNeural"},
            "en-US": {"homem": "en-US-GuyNeural", "mulher": "en-US-AriaNeural"},
            "en-GB": {"homem": "en-GB-RyanNeural", "mulher": "en-GB-SoniaNeural"},
            "es-MX": {"homem": "es-MX-JorgeNeural", "mulher": "es-MX-DaliaNeural"},
            "es-ES": {"homem": "es-ES-AlvaroNeural", "mulher": "es-ES-ElviraNeural"},
            "fr-FR": {"homem": "fr-FR-HenriNeural", "mulher": "fr-FR-DeniseNeural"},
            "de-DE": {"homem": "de-DE-ConradNeural", "mulher": "de-DE-KatjaNeural"},
            "it-IT": {"homem": "it-IT-DiegoNeural", "mulher": "it-IT-ElsaNeural"},
        }
        voz = vozes.get(idioma, {}).get(genero, "pt-BR-AntonioNeural")
        ajustes = {"jovem": ("+10Hz", "+8%"), "adulto": ("-4Hz", "+0%"), "maduro": ("-14Hz", "-10%")}
        pitch, rate = ajustes.get(idade, ("-4Hz", "+0%"))
        return voz, pitch, rate
    return "pt-BR-AntonioNeural", "-4Hz", "-4%"

async def sintetizar_com_legenda(texto, saida_mp3, saida_srt, voz="pt-BR-AntonioNeural", pitch="-6Hz", rate="-5%"):
    texto = limpar_texto_narracao(texto)
    comm = edge_tts.Communicate(texto, voz, pitch=pitch, rate=rate)
    sub = edge_tts.SubMaker()
    with open(saida_mp3, "wb") as f_mp3:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f_mp3.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                sub.feed(chunk)
    with open(saida_srt, "w", encoding="utf-8") as f_srt:
        f_srt.write(sub.get_srt())

def montar_video_dinamico(lista_mp3, lista_midia, saida_final, texto_completo=""):
    print('[DIAG-MVD] START midias=' + str(len(lista_midia)) + ' texto_len=' + str(len(texto_completo)))
    os.makedirs("producao_pronta/capitulos", exist_ok=True)
    ff = obter_ffmpeg()
    audio_full = "producao_pronta/capitulos/narracao_completa.mp3"
    srt_full = "producao_pronta/capitulos/legendas.srt"
    try:
        v_id, v_pitch, v_rate = resolver_voz_e_idade(os.environ.get("VOZ_CEO", "pt-BR-AntonioNeural|-6Hz|-5%"))
        asyncio.run(sintetizar_com_legenda(texto_completo or "Conteudo produzido pela Fabrica Autonoma.", audio_full, srt_full, voz=v_id, pitch=v_pitch, rate=v_rate))
        print('[DIAG-AUD] audio_size=' + str(os.path.getsize(audio_full) if os.path.exists(audio_full) else 0))
    except Exception as e:
        print('[DIAG-ERR-TTS] ' + type(e).__name__ + ': ' + str(e))
        import traceback; traceback.print_exc()
        return False
    if not os.path.exists(audio_full) or os.path.getsize(audio_full) < 2000:
        return False
    cenas_mp4 = list()
    if lista_midia:
        for i in range(max(16, len(lista_midia) * 2)):
            arq = lista_midia[i % len(lista_midia)]
            dur_take = "4" if i < 4 else "9"
            c_out = f"producao_pronta/capitulos/take_{i+1}.mp4"
            if arq.lower().endswith(".mp4"):
                cmd = [ff, "-y", "-i", arq, "-t", dur_take, "-an", "-vf", "scale=2160:1215:force_original_aspect_ratio=increase,crop=2160:1215,zoompan=z='min(zoom+0.0012,1.12)':d=220:s=1920x1080:fps=24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", c_out]
            else:
                cmd = [ff, "-y", "-loop", "1", "-i", arq, "-t", dur_take, "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=24", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", c_out]
            subprocess.run(cmd, capture_output=True, check=False)
            if os.path.exists(c_out) and os.path.getsize(c_out) > 8000:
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
    from estudio2_avancado import gerar_legenda_dinamica_ass
    usar_din = os.environ.get("TIPO_LEGENDA", "dinamica") == "dinamica"
    ass_path = gerar_legenda_dinamica_ass(texto_completo or "Fabrica Autonoma", max(15, len((texto_completo or "").split()) * 0.42)) if usar_din else ""
    leg_src = (ass_path if (usar_din and ass_path and os.path.exists(ass_path)) else srt_full).replace(chr(92), "/")
    vf_leg = f"subtitles='{leg_src}'" if usar_din else f"subtitles='{leg_src}':force_style='Fontsize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Alignment=2'"
    cmd_final = [ff, "-y", "-i", trilha_vis, "-i", audio_full, "-map", "0:v:0", "-map", "1:a:0", "-vf", vf_leg, "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-shortest", saida_final]
    subprocess.run(cmd_final, capture_output=True, check=False)
    if not os.path.exists(saida_final) or os.path.getsize(saida_final) < 20000:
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
    print('[DIAG-PPRC] START')
    os.makedirs("producao_pronta/audios", exist_ok=True)
    termos = termos_visuais if isinstance(termos_visuais, list) else [termos_visuais, "human emotion", "psychology", "people"]
    midias_meta = buscar_midia_6_fontes(termos, qtd_total=20)
    texto_unificado = "\n\n".join(capitulos_texto)
    midias = [m["path"] for m in midias_meta]
    try:
        from busca_semantica import montar_manifesto, salvar_manifesto
        manifesto = montar_manifesto(texto_unificado, midias_meta, max_cenas=8)
        run_id = os.getenv("GITHUB_RUN_ID", "local")
        os.makedirs("relatorios", exist_ok=True)
        salvar_manifesto(manifesto, f"relatorios/EST2_MIDIA_MANIFEST_{run_id}.json")
        ordenadas = [e["midia_path"] for e in manifesto["escolhas"] if e.get("midia_path")]
        if ordenadas:
            midias = ordenadas
        print(f"[DIAG-SEM] cenas={manifesto['total_cenas']} midias_escolhidas={len(midias)}")
    except Exception as e:
        print(f"[DIAG-SEM-ERR] {type(e).__name__}: {e}")
    video_final = "producao_pronta/VIDEO_MESTRE_REVISAO_CEO.mp4"
    ok_vid = montar_video_dinamico(list(), midias, video_final, texto_completo=texto_unificado)
    cortes = gerar_cortes_derivados(video_final) if ok_vid else list()
    with open("producao_pronta/ROTEIRO_CAPITULOS_CEO.txt", "w", encoding="utf-8") as f:
        f.write(f"NICHO: {nicho}\nSTATUS: AGUARDANDO REVISAO E APROVACAO DO CEO (VETO/AJUSTE LIBERADO)\n\n" + "\n\n--- PROXIMO CAPITULO ---\n\n".join(capitulos_texto))
    with open("producao_pronta/ARTIGO_SEO_GEO_SCHEMA.html", "w", encoding="utf-8") as f:
        f.write(artigo_html)
    import re as _re
    txt_limpo = _re.sub(r"<[^>]+>", "\n", artigo_html).strip()
    open("producao_pronta/ARTIGO_SUBSTACK_MEDIUM.md", "w", encoding="utf-8").write(f"# {nicho}\n\n{txt_limpo}\n")
    shutil.copy2("producao_pronta/ARTIGO_SUBSTACK_MEDIUM.md", "relatorios/ARTIGO_SUBSTACK_MEDIUM.md")
    try:
        subprocess.run(["pip", "install", "-q", "python-docx"], capture_output=True, check=False)
        import docx
        doc_w = docx.Document()
        doc_w.add_heading(nicho, level=1)
        for par in [p_x.strip() for p_x in txt_limpo.splitlines() if p_x.strip()]:
            doc_w.add_paragraph(par)
        doc_w.save("producao_pronta/ARTIGO_WORD_EDITAVEL.docx")
        shutil.copy2("producao_pronta/ARTIGO_WORD_EDITAVEL.docx", "relatorios/ARTIGO_WORD_EDITAVEL.docx")
    except Exception:
        pass
    for _src, _dst in [(video_final, "relatorios/VIDEO_MESTRE_REVISAO_CEO.mp4"), ("producao_pronta/ROTEIRO_CAPITULOS_CEO.txt", "relatorios/ROTEIRO_CAPITULOS_CEO.txt"), ("producao_pronta/ARTIGO_SEO_GEO_SCHEMA.html", "relatorios/ARTIGO_SEO_GEO_SCHEMA.html")]:
        if os.path.exists(_src):
            shutil.copy2(_src, _dst)
    return {
        "video_mestre": video_final if ok_vid else "Pendente",
        "tamanho_mb": round(os.path.getsize(video_final) / (1024 * 1024), 2) if ok_vid else 0,
        "total_cortes": len(cortes),
        "clipes_pixabay": len(midias_meta), "clipes_usados": len(midias)
    }

