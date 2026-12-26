import os, json, re, asyncio, subprocess
from fabrica_producao_midia import limpar_texto_narracao, resolver_voz_e_idade, obter_ffmpeg, produzir_pacote_revisao_ceo

CONTEXTO_SHARED = "relatorios/contexto_radar_compartilhado.json"

def salvar_contexto_estudio1(nicho, escopo, tese, radar, titulo):
    os.makedirs("relatorios", exist_ok=True)
    with open(CONTEXTO_SHARED, "w", encoding="utf-8") as f:
        json.dump({"nicho": nicho, "escopo": escopo, "tese": tese, "radar": radar, "titulo": titulo}, f, ensure_ascii=False, indent=2)

def carregar_contexto_estudio1():
    if os.path.exists(CONTEXTO_SHARED):
        try:
            return json.load(open(CONTEXTO_SHARED, "r", encoding="utf-8"))
        except Exception:
            pass
    return {}

def fatiar_texto_audiobook(texto, max_chars=2400):
    limpo = limpar_texto_narracao(texto)
    paragrafos = [p.strip() for p in limpo.splitlines() if p.strip()]
    blocos, atual = [], ""
    for p in paragrafos:
        if len(atual) + len(p) + 2 <= max_chars:
            atual = (atual + "\n\n" + p).strip()
        else:
            if atual: blocos.append(atual)
            atual = p[:max_chars]
    if atual: blocos.append(atual)
    return blocos or [limpo[:max_chars]]
async def _sintetizar_blocos_edge(blocos, voz_id, rate, pitch, pasta="producao_pronta/audiobook_partes"):
    import edge_tts
    os.makedirs(pasta, exist_ok=True)
    arqs = []
    for idx, b in enumerate(blocos, 1):
        out = os.path.join(pasta, f"parte_{idx:03d}.mp3")
        com = edge_tts.Communicate(b, voz_id, rate=rate, pitch=pitch)
        await com.save(out)
        arqs.append(out)
    return arqs

def gerar_audiobook_mp3(texto, voz_ceo="pt-BR-maduro-65", saida="relatorios/AUDIOBOOK_COMPLETO_CEO.mp3"):
    os.makedirs("relatorios", exist_ok=True)
    voz_id, rate, pitch = resolver_voz_e_idade(voz_ceo)
    blocos = fatiar_texto_audiobook(texto)
    partes = asyncio.run(_sintetizar_blocos_edge(blocos, voz_id, rate, pitch))
    lista_txt = "producao_pronta/audiobook_partes/lista_ffmpeg.txt"
    with open(lista_txt, "w", encoding="utf-8") as f:
        for p in partes: f.write(f"file '{os.path.abspath(p)}'\n")
    ff = obter_ffmpeg()
    subprocess.run([ff, "-y", "-f", "concat", "-safe", "0", "-i", lista_txt, "-c", "copy", saida], capture_output=True, check=False)
    return saida if os.path.exists(saida) else (partes[0] if partes else "")
from estudio2_avancado import extrair_inteligencia_url, buscar_tendencias_tempo_real, processar_camadas_avancadas_e2
from estudio3_avancado import gerar_ebook_pdf_comercial, gerar_pin_infografico_png, gerar_schema_geo_llms, gerar_audiograma_mp4, gerar_pacote_postagem

def executar_extras_estudios(ordem, nicho, texto_base):
    est = str(ordem.get("estudio") or "1")
    funil = ordem.get("funil") or ""
    gerar_pacote_postagem(nicho, nicho, funil)
    if est == "2":
        return processar_camadas_avancadas_e2(nicho, texto_base, usar_avatar=(ordem.get("modo_avatar")=="avatar_falante"), usar_rembg=(ordem.get("modo_avatar")=="rembg_cenario"), usar_musica_ia=(ordem.get("pos_e2")=="musica_ia_original"))
    if est == "3":
        gerar_ebook_pdf_comercial(nicho, texto_base, funil)
        gerar_pin_infografico_png(nicho, [l for l in texto_base.splitlines() if l.strip()][:6])
        gerar_schema_geo_llms(nicho, texto_base)
        if os.path.exists("relatorios/AUDIOBOOK_COMPLETO_CEO.mp3"): gerar_audiograma_mp4("relatorios/AUDIOBOOK_COMPLETO_CEO.mp3")
        return {"pdf": "relatorios/EBOOK_COMERCIAL_CEO.pdf", "pin": "relatorios/PIN_PINTEREST_1000x1500.png", "seo_geo": "relatorios/SCHEMA_SEO_GEO.json"}
    return {}
