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
