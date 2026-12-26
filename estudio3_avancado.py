import os, json, re
from PIL import Image, ImageDraw
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def gerar_ebook_pdf_comercial(titulo, texto, funil_link="", saida_pdf="relatorios/EBOOK_COMERCIAL_CEO.pdf"):
    os.makedirs("relatorios", exist_ok=True)
    c = canvas.Canvas(saida_pdf, pagesize=A4)
    w, h = A4
    c.setFillColorRGB(0.06, 0.09, 0.16)
    c.rect(0, 0, w, h, fill=1)
    c.setFillColorRGB(0.98, 0.8, 0.08)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(50, h - 140, titulo[:48])
    c.setFillColorRGB(0.9, 0.94, 0.98)
    c.setFont("Helvetica", 12)
    if funil_link: c.drawString(50, h - 180, f"Acesso Oficial / Oferta: {funil_link[:65]}")
    c.showPage()
    y = h - 60
    c.setFont("Helvetica", 11)
    for par in [p.strip() for p in texto.splitlines() if p.strip()]:
        for i in range(0, len(par), 88):
            if y < 65: c.showPage(); y = h - 60; c.setFont("Helvetica", 11)
            c.drawString(50, y, par[i:i+88])
            y -= 16
        y -= 8
    c.save()
    return saida_pdf
def gerar_pin_infografico_png(titulo, pontos, saida_png="relatorios/PIN_PINTEREST_1000x1500.png"):
    os.makedirs("relatorios", exist_ok=True)
    img = Image.new("RGB", (1000, 1500), (17, 24, 39))
    drw = ImageDraw.Draw(img)
    drw.rectangle([40, 40, 960, 1460], outline=(56, 189, 248), width=6)
    drw.text((80, 100), titulo.upper()[:42], fill=(250, 204, 21))
    y = 240
    for idx, pt in enumerate(pontos[:6], 1):
        drw.rectangle([80, y, 920, y+150], fill=(30, 41, 59))
        drw.text((110, y+45), f"{idx}. {pt[:58]}", fill=(241, 245, 249))
        y += 185
    img.save(saida_png)
    return saida_png

def gerar_schema_geo_llms(titulo, resumo, url_alvo="https://pages.dev"):
    os.makedirs("relatorios", exist_ok=True)
    schema = {"@context": "https://schema.org", "@type": "Article", "headline": titulo, "description": resumo[:240], "url": url_alvo}
    open("relatorios/SCHEMA_SEO_GEO.json", "w", encoding="utf-8").write(json.dumps(schema, ensure_ascii=False, indent=2))
    open("relatorios/llms.txt", "w", encoding="utf-8").write(f"# {titulo}\n> {resumo[:300]}\n- Fonte: {url_alvo}\n")
    return "relatorios/SCHEMA_SEO_GEO.json"
import subprocess
from fabrica_producao_midia import obter_ffmpeg

def gerar_audiograma_mp4(audio_mp3, capa_png="relatorios/THUMBNAIL_AB_CEO.png", saida_mp4="relatorios/AUDIOGRAMA_REELS_CEO.mp4"):
    if not os.path.exists(audio_mp3): return ""
    ff = obter_ffmpeg()
    if not os.path.exists(capa_png):
        Image.new("RGB", (1080, 1920), (15, 23, 42)).save(capa_png)
    fc = "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[bg];[1:a]showwaves=s=960x220:mode=cline:colors=0xfacc15[sw];[bg][sw]overlay=(W-w)/2:H-360[v]"
    subprocess.run([ff, "-y", "-loop", "1", "-i", capa_png, "-i", audio_mp3, "-filter_complex", fc, "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", "-shortest", saida_mp4], capture_output=True, check=False)
    return saida_mp4 if os.path.exists(saida_mp4) else ""

def gerar_pacote_postagem(nicho, titulo, funil_link=""):
    os.makedirs("relatorios", exist_ok=True)
    txt = f"TITULO CTR: {titulo}\n\nDESCRICAO SEO:\nDescubra tudo sobre {nicho}. Acesse o material completo: {funil_link}\n\nTIMESTAMPS YOUTUBE:\n00:00 Introducao\n00:15 Ponto Principal\n00:45 Conclusao & Proximo Passo\n\nHASHTAGS:\n#{nicho.replace(' ','')} #Dicas #Conteudo #Ebook\n\nCOMENTARIO FIXADO:\nGaranta seu acesso aqui: {funil_link}\n"
    open("relatorios/PACOTE_POSTAGEM_CEO.txt", "w", encoding="utf-8").write(txt)
    return "relatorios/PACOTE_POSTAGEM_CEO.txt"
