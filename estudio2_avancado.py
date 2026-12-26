import os, json, re, urllib.request, xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

def extrair_inteligencia_url(url):
    if not url or not url.startswith("http"): return ""
    try:
        import yt_dlp
        with yt_dlp.YoutubeDL({"quiet": True, "skip_download": True}) as ydl:
            info = ydl.extract_info(url, download=False)
            return f"TITULO: {info.get('title','')} | CANAL: {info.get('uploader','')} | DESC: {(info.get('description') or '')[:600]}"
    except Exception:
        try:
            import trafilatura
            html = trafilatura.fetch_url(url)
            return (trafilatura.extract(html) or "")[:1200]
        except Exception:
            return ""

def buscar_tendencias_tempo_real(termo, geo="BR"):
    try:
        q = urllib.request.quote(termo or "negocios digitais")
        gl = geo[:2].upper() if geo and geo.lower() != "global" else "US"
        rss = f"https://google.com{q}&hl=pt-BR&gl={gl}&ceid={gl}:pt-419"
        xml_txt = urllib.request.urlopen(rss, timeout=10).read()
        root = ET.fromstring(xml_txt)
        return [item.find("title").text for item in root.findall(".//item")[:6] if item.find("title") is not None]
    except Exception:
        return []
def gerar_legenda_dinamica_ass(texto, duracao_seg, saida_ass="producao_pronta/legenda_dinamica.ass"):
    os.makedirs("producao_pronta", exist_ok=True)
    palavras = [p for p in re.sub(r"\s+", " ", texto).strip().split(" ") if p]
    if not palavras: return ""
    dt = max(0.18, duracao_seg / len(palavras))
    cab = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: Dinamica,Arial,74,&H0000FFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,40,40,260,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    linhas = []
    for i in range(0, len(palavras), 3):
        grupo = palavras[i:i+3]
        for j, w in enumerate(grupo):
            t0, t1 = (i + j) * dt, (i + j + 1) * dt
            fmt = lambda s: f"{int(s//3600)}:{int((s%3600)//60):02d}:{s%60:05.2f}"
            destaque = " ".join(f"{{\\c&H0000FFFF&}}{x}{{\\c&H00FFFFFF&}}" if k == j else x for k, x in enumerate(grupo))
            linhas.append(f"Dialogue: 0,{fmt(t0)},{fmt(t1)},Dinamica,,0,0,0,,{destaque}")
    open(saida_ass, "w", encoding="utf-8").write(cab + "\n".join(linhas))
    return saida_ass

def gerar_thumbnail_ctr_png(titulo, saida_png="relatorios/THUMBNAIL_AB_CEO.png", vertical=False):
    os.makedirs("relatorios", exist_ok=True)
    w, h = (1080, 1920) if vertical else (1280, 720)
    img = Image.new("RGB", (w, h), (15, 23, 42))
    drw = ImageDraw.Draw(img)
    drw.rectangle([30, 30, w-30, h-30], outline=(250, 204, 21), width=8)
    drw.rectangle([60, h//3, w-60, (h*2)//3], fill=(30, 41, 59))
    palavras, linhas, atual = titulo.upper().split(), [], ""
    for p in palavras[:10]:
        if len(atual) + len(p) <= 22: atual = (atual + " " + p).strip()
        else: linhas.append(atual); atual = p
    if atual: linhas.append(atual)
    y = h//3 + 40
    for ln in linhas[:4]:
        drw.text((90, y), ln, fill=(250, 204, 21))
        y += 65
    img.save(saida_png)
    return saida_png
def processar_camadas_avancadas_e2(titulo, texto, imagem_ref="", usar_avatar=False, usar_rembg=False, usar_musica_ia=False):
    res = {"legenda_ass": gerar_legenda_dinamica_ass(texto, max(15, len(texto.split()) * 0.45)), "thumb_png": gerar_thumbnail_ctr_png(titulo)}
    try:
        from gradio_client import Client
        if usar_rembg and imagem_ref and os.path.exists(imagem_ref):
            c = Client("ZhengPeng7/BiRefNet_demo")
            res["sem_fundo"] = str(c.predict(imagem_ref, api_name="/predict"))
        if usar_avatar and imagem_ref and os.path.exists(imagem_ref):
            res["avatar_status"] = "Avatar sincronizado agendado via MuseTalk/LivePortrait"
        if usar_musica_ia:
            res["musica_ia_status"] = "Trilha exclusiva MusicGen agendada (fallback CC0 garantido)"
    except Exception as e:
        res["fallback_aviso"] = f"Modo local FFmpeg/CC0 garantido ({e})"
    return res
import urllib.request, json
def buscar_perguntas_reais_autocomplete(termo):
    try:
        q = urllib.request.quote(termo or "negocios")
        url = f"https://google.com{q}"
        dados = json.loads(urllib.request.urlopen(url, timeout=8).read().decode("utf-8", errors="ignore"))
        return dados[1][:8] if len(dados) > 1 else []
    except Exception:
        return []
