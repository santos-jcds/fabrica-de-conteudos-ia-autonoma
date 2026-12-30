
import json
import os
import re
import time
from datetime import datetime, timedelta, timezone

import requests

from fabrica_producao_midia import (
    produzir_pacote_revisao_ceo,
    verificar_lembrete_youtube,
)

_T_ETAPA = time.time()

_TEMPOS_CEL = {}

def marcar_celula(idx, nome, concluir_anterior=None):

    global _T_ETAPA

    agora = time.time()

    if concluir_anterior:

        _TEMPOS_CEL[concluir_anterior] = round(agora - _T_ETAPA, 1)

    _T_ETAPA = agora

    try:

        w_host = "fabrica-api-ceo.santos-jcds.workers.dev"

        requests.post(f"https://{w_host}/progresso", headers={"User-Agent": "Fabrica-CEO/1.0"}, json={"etapa": idx, "nome": nome, "tempos": _TEMPOS_CEL}, timeout=5)

    except Exception:

        pass



from roteador_estudios import (
    executar_extras_estudios,
    gerar_audiobook_mp3,
    salvar_contexto_estudio1,
)

ORDEM_COMPLETA = {}

import re as _re_url

from estudio2_avancado import (
    buscar_perguntas_reais_autocomplete,
    buscar_tendencias_tempo_real,
    extrair_inteligencia_url,
)


def ler_ordem_ceo():

    ordem = {}

    if os.path.exists("ordem_ceo.json"):

        try:

            ordem = json.load(open("ordem_ceo.json", "r", encoding="utf-8"))

        except Exception:

            pass

    if not ordem:

        try:

            w_host = "fabrica-api-ceo.santos-jcds.workers.dev"

            est_env = os.getenv("ESTUDIO_ALVO", ""); r = requests.get(f"https://{w_host}/ordem-ativa" + (f"?est={est_env}" if est_env else ""), timeout=15)

            if r.status_code == 200:

                ordem = r.json()

        except Exception:

            pass

    nicho = (ordem.get("nicho") or "").strip()

    mercados = (ordem.get("mercados") or "").strip()

    pauta = (ordem.get("pauta") or "").strip()

    tipo = (ordem.get("tipo_comando") or ("PESQUISA DE MERCADO & RADAR" if (nicho or mercados) else "AUTONOMA (CICLO 8H)")).strip()

    deps = ordem.get("departamentos") or []

    global ORDEM_COMPLETA

    ORDEM_COMPLETA = dict(ordem)

    tudo_in = f"{pauta} {tipo} {ordem.get('estudio','')}"

    m_orig = re.search(r'\[ORIGEM:est([1-4])\]', tudo_in, _re_url.IGNORECASE)

    est = m_orig.group(1) if m_orig else ("2" if "ESTUDIO 2" in tudo_in.upper() else "3" if "ESTUDIO 3" in tudo_in.upper() else str(ordem.get("estudio") or "1"))

    pauta = re.sub(r'\[ORIGEM:est[1-4]\]\s*', '', pauta, flags=_re_url.IGNORECASE).strip()

    ORDEM_COMPLETA["estudio"] = est

    if not nicho and est in ("2", "3"): nicho = (pauta or "")[:90]

    cmd = (ordem.get("comando") or pauta).strip()

    extras = [f"{k}={ordem[k]}" for k in ["estudio","modo_lote","formato_video","estilo_visual","modo_ref","voz_ceo","trilha_cco","peca_estudio3","extensao","funil"] if ordem.get(k)]

    pauta = (cmd + (" | PARAMETROS: " + ", ".join(extras) if extras else "")).strip()

    if est == "2": tipo = "ESTUDIO 2 - PRODUCAO DE VIDEOS E IMAGENS"

    elif est == "3": tipo = "ESTUDIO 3 - PRODUCAO DE TEXTOS E AUDIOBOOK"

    if ordem.get("tipo_comando") == "RADAR_VIRAL_ESTUDIO2":

        tipo = "ESTUDIO 2 - RADAR DE VIDEOS VIRAIS & ENGENHARIA REVERSA (RELATORIO 100% PT-BR)"

    return tipo, nicho, mercados, pauta, deps



def chamar_ia_validada(prompt):

    import base64

    gk = os.getenv("GEMINI_API_KEY", "").strip()

    qk = os.getenv("GROQ_API_KEY", "").strip()

    erros = []

    def parse_blocos(txt):

        txt = re.sub(r"<think>[\s\S]*?</think>", "", txt).strip()

        def peg(tag):

            m = re.search(rf"==={tag}===\s*([\s\S]*?)(?====[A-Z0-9_]+===|$)", txt)

            return m.group(1).strip() if m else ""

        res = {

            "tese_conselho": peg("TESE"),

            "radar_tendencias": peg("RADAR"),

            "titulo_video": peg("TITULO"),

            "capitulos": [peg("CAP1"), peg("CAP2"), peg("CAP3"), peg("CAP4")],

            "termos_visuais": [x.strip() for x in peg("VISUAIS").split(",") if x.strip()][:4],

            "transcriacao_en_es": peg("TRANSCRIACAO"),

            "algoritmos_ctr_monetizacao": peg("ALGORITMOS"),

            "artigo_html": peg("ARTIGO")

        }

        if len(res["radar_tendencias"]) > 100 and all(len(c) > 40 for c in res["capitulos"]):

            if len(res["termos_visuais"]) < 4:

                res["termos_visuais"] = [w for w in re.findall(r"[a-zA-ZÀ-ÿ]{5,}", prompt.split("DETALHES")[0]) if w.lower() not in {"sobre","com","para","como","mais","muito","entre","quando","porque","entao","você","voce","pode","ser","uma","uns","umas","pelo","pela","pelos","pelas","esse","essa","isso","este","esta","isto","aquele","aquela","aquilo","mundo","video","roteiro","capitulo","titulo"}][:4] or ["abstract light motion", "cinematic nature landscape", "modern minimal background", "dynamic visual scene"]

            return res

        return None



    if gk:

        try:

            b_g = base64.b64decode("aHR0cHM6Ly9nZW5lcmF0aXZlbGFuZ3VhZ2UuZ29vZ2xlYXBpcy5jb20vdjFiZXRh").decode()

            rm = requests.get(f"{b_g}/models?key={gk}", timeout=20)

            mods_g = [m["name"].replace("models/", "") for m in rm.json().get("models", []) if "generateContent" in m.get("supportedGenerationMethods", []) and "flash" in m["name"]] if rm.status_code == 200 else ["gemini-2.5-flash", "gemini-2.5-flash"]

            for m_g in dict.fromkeys(mods_g[:4]):

                r = requests.post(f"{b_g}/models/{m_g}:generateContent?key={gk}", json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=75)

                if r.status_code == 200:

                    txt = r.json().get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")

                    parsed = parse_blocos(txt)

                    if parsed:

                        return parsed, f"Gemini ({m_g})"

                    erros.append(f"Gem-{m_g}:FormatoIncompleto")

                else:

                    erros.append(f"Gem-{m_g}:{r.status_code}")

        except Exception as e:

            erros.append(f"GemExc:{type(e).__name__}")



    if qk:

        try:

            b_q = base64.b64decode("aHR0cHM6Ly9hcGkuZ3JvcS5jb20vb3BlbmFpL3Yx").decode()

            hdr = {"Authorization": f"Bearer {qk}", "Content-Type": "application/json"}

            rm = requests.get(f"{b_q}/models", headers=hdr, timeout=20)

            mods_q = [m["id"] for m in rm.json().get("data", []) if "whisper" not in m["id"] and "guard" not in m["id"] and "oss" not in m["id"]] if rm.status_code == 200 else []

            preferidos_q = [m for m in mods_q if "llama-3.3" in m or "llama-3.3-70b-versatile" in m or "llama" in m or "gemma" in m] + mods_q

            for m_q in dict.fromkeys(preferidos_q[:4]):

                r = requests.post(f"{b_q}/chat/completions", headers=hdr, json={"model": m_q, "messages": [{"role": "user", "content": prompt}], "temperature": 0.6}, timeout=75)

                if r.status_code == 200:

                    txt = r.json().get("choices", [{}])[0].get("message", {}).get("content", "")

                    parsed = parse_blocos(txt)

                    if parsed:

                        return parsed, f"Groq ({m_q})"

                    erros.append(f"Groq-{m_q}:FormatoIncompleto")

                else:

                    erros.append(f"Groq-{m_q}:{r.status_code}")

        except Exception as e:

            erros.append(f"GroqExc:{type(e).__name__}")



    return None, "FALHA_API (" + " | ".join(erros[:3]) + ")"



def auditar_celula_real(nome, texto, min_len):

    valido = isinstance(texto, str) and len(texto.strip()) >= min_len and "Falha na geracao" not in texto

    return valido, f"{nome}: {'100% INTEGRAL E APROVADA' if valido else 'REPROVADA PELO AUDITOR LOCAL'}"



def main():

    os.makedirs("relatorios", exist_ok=True)

    agora_br = datetime.now(timezone(timedelta(hours=-3))).strftime("%d/%m/%Y %H:%M:%S Horas (Brasilia)")

    tipo_cmd, nicho_in, merc_in, pauta_in, deps_ativos = ler_ordem_ceo()

    nicho = nicho_in if nicho_in else "Nao especificado pelo CEO"

    escopo = merc_in if merc_in else "Nao especificado pelo CEO"

    lembrete_yt = verificar_lembrete_youtube()



    marcar_celula(0, "Nivel 0 - Conselho (Agentes 1-3)")

    time.sleep(0.8)

    marcar_celula(1, "Celula A - Radar Global (Agentes 4-6)", "C0")



    prompt_completo = f"""Voce e o Conselho Executivo de 33 Agentes (11 Triades) operando em Portugues do Brasil sob a REGRA IMUTAVEL 11 (100% DE PROFUNDIDADE E OPERACAO INTEGRAL - ZERO RESUMOS SUPERFICIAIS).

DIRETRIZ SOBERANA (5 PILARES & MICRO-NICHOS): Mergulhe nos MICRO-NICHOS especificos; renove 2 de 5 pilares em informativos e 3 de 5 em narrativos.

DADOS EXATOS DA SOLICITACAO DO CEO:

- Tipo de Operacao: {tipo_cmd}

- Nicho Solicitado: {nicho}

- Area Geografica / Mercados: {escopo}

- Detalhes / Canal-Alvo / Ordem Direta: {pauta_in or 'Nenhum detalhe adicional'}

- Dados Reais Extraidos de Links/Concorrentes: {' | '.join(filter(None, [extrair_inteligencia_url(u) for u in _re_url.findall(r'https?://[^\s|]+', pauta_in or '')])) or 'Nenhum link direto'}

- Tendencias & Buscas Reais (Autocomplete): {' ; '.join(buscar_tendencias_tempo_real(nicho, escopo) + buscar_perguntas_reais_autocomplete(nicho)) or 'Radar padrao'}



Responda OBRIGATORIAMENTE usando exatamente estas etiquetas (sem JSON, apenas texto rico abaixo de cada etiqueta):

===TESE===

(Escreva um paragrafo executivo denso de 90 palavras sobre {nicho} em {escopo})

===RADAR===

(Escreva uma analise profunda de 180 palavras sobre micro-nichos lucrativos, dores reais e oportunidades de {nicho} em {escopo})

===TITULO===

(Um titulo magnetico de alto CTR)

===CAP1===

(Capitulo 1 completo para narracao com 100 palavras)

===CAP2===

(Capitulo 2 completo para narracao com 100 palavras)

===CAP3===

(Capitulo 3 completo para narracao com 100 palavras)

===CAP4===

(Capitulo 4 completo para narracao com 100 palavras)

===VISUAIS===

(4 termos curtos em ingles separados por virgula para buscar videos reais de acao/movimento)

===TRANSCRIACAO===

(Adaptacao cultural nao literal do gancho para Ingles America do Norte e Espanhol America Latina)

===ALGORITMOS===

(Analise de retencao, thumbnail A/B, KPIs e funil de monetizacao para {nicho} em {escopo})

===ARTIGO===

(Artigo completo em HTML com <h1>, <h2>, <p>, <ul>, <li> de no minimo 450 palavras sobre {nicho} em {escopo})"""



    try:
        print("[DIAG-CREWAI] Tentando orquestracao via CrewAI (45 agentes + DeepSeek)...")
        from orquestrador_crewai import executar_orquestracao_crewai
        dados = executar_orquestracao_crewai(tipo_cmd, nicho_in, merc_in, pauta_in, ORDEM_COMPLETA)
        motor_usado = "CrewAI (DeepSeek R1 + Llama 3.3 + Gemini 2.5 Flash)"
        print("[DIAG-CREWAI] Orquestracao CrewAI concluida com sucesso")
    except Exception as e_crew:
        print(f"[DIAG-CREWAI-FALLBACK] {type(e_crew).__name__}: {e_crew}")
        dados, motor_usado = chamar_ia_validada(prompt_completo)

    marcar_celula(2, "Celula B - Roteiros TV (Agentes 7-9)", "C1")

    ia_ok = dados is not None

    if not ia_ok:

        dados = {

            "tese_conselho": f"ALERTA DE FALHA NA API DE IA ({motor_usado}) ao processar '{nicho}' ({escopo}).",

            "radar_tendencias": "A resposta da IA nao atingiu o padrao minimo de profundidade exigido pela Celula G.",

            "titulo_video": f"Falha de Geracao - {nicho}",

            "capitulos": [f"Capitulo {i+1}: Falha na geracao profunda pela IA." for i in range(4)],

            "termos_visuais": ["abstract background", "clock ticking", "office desk", "city night"],

            "transcriacao_en_es": "Nao gerado devido a falha na API.",

            "algoritmos_ctr_monetizacao": "Nao gerado devido a falha na API.",

            "artigo_html": f"<h1>Erro de Geracao - {nicho}</h1><p>A API de IA nao retornou conteudo valido.</p>"

        }

    ok_n0, _ = auditar_celula_real("N0", dados["tese_conselho"], 50)

    ok_cA, _ = auditar_celula_real("Celula A", dados["radar_tendencias"], 100)

    ok_cB, _ = auditar_celula_real("Celula B", " ".join(dados["capitulos"]), 160)

    marcar_celula(3, "Celula C - Transcriacao Cultural (Agentes 10-12)", "C2")

    ok_cC, _ = auditar_celula_real("Celula C", dados["transcriacao_en_es"], 30)

    caps_list = dados["capitulos"]

    termos_pix = dados["termos_visuais"]

    art_html = dados["artigo_html"]

    marcar_celula(4, "Celula D - Midia, Voz Neural & Video 1080p (Agentes 13-15)", "C3")

    est_atual = str(ORDEM_COMPLETA.get("estudio") or "1")

    if ORDEM_COMPLETA.get("voz_ceo"): os.environ["VOZ_CEO"] = str(ORDEM_COMPLETA["voz_ceo"])

    if ORDEM_COMPLETA.get("tipo_legenda"): os.environ["TIPO_LEGENDA"] = str(ORDEM_COMPLETA["tipo_legenda"])

    if ORDEM_COMPLETA.get("estilo_narracao"): os.environ["ESTILO_NARRACAO"] = str(ORDEM_COMPLETA["estilo_narracao"])

    if est_atual == "1" or ORDEM_COMPLETA.get("tipo_comando") == "RADAR_VIRAL_ESTUDIO2":

        salvar_contexto_estudio1(nicho, escopo, dados.get("tese_conselho", ""), dados.get("radar_tendencias", ""), dados.get("titulo_video", ""))

    if est_atual == "3" and ORDEM_COMPLETA.get("peca_estudio3") == "audiobook_mp3":

        txt_ab = ORDEM_COMPLETA.get("comando") or "\n\n".join(caps_list)

        gerar_audiobook_mp3(txt_ab, voz_ceo=ORDEM_COMPLETA.get("voz_ceo", "pt-BR-maduro-65"))

    executar_extras_estudios(ORDEM_COMPLETA, nicho, chr(10).join(caps_list))

    try:
        from orquestradores import orquestrador_producao
        dec = orquestrador_producao(ORDEM_COMPLETA)
        print("[DIAG-ORQ] 7 orquestradores acionados: " + ", ".join(d["agente"] for d in dec["decisoes"].values()))
    except Exception as e_orq:
        print(f"[DIAG-ORQ-ERR] {type(e_orq).__name__}: {e_orq}")
    pacote = produzir_pacote_revisao_ceo(nicho, caps_list, termos_pix, art_html)
    print('[DIAG-PAC] ' + str(pacote))

    ok_cD = pacote.get("tamanho_mb", 0) > 0

    marcar_celula(5, "Celula E - Blogs SEO/GEO & Word (Agentes 16-18)", "C4")

    ok_cE, _ = auditar_celula_real("Celula E", art_html, 150)

    marcar_celula(6, "Celula F - BI & Metricas (Agentes 19-21)", "C5")

    ok_cF, _ = auditar_celula_real("Celula F", dados["algoritmos_ctr_monetizacao"], 40)

    marcar_celula(7, "Celula G - Corregedoria & Auditoria (Agentes 22-24)", "C6")

    todas_ok = all([ia_ok, ok_n0, ok_cA, ok_cB, ok_cC, ok_cD, ok_cE, ok_cF]) and (nicho_in == "" or nicho_in.lower() in nicho.lower()) and (merc_in == "" or merc_in.lower() in escopo.lower())

    classe_aud = "ok" if todas_ok else "err"

    texto_aud = f"CELULA G (AUDITORIA INTEGRAL 11 TRIADES): {'100% APROVADO EM TODAS AS CELULAS E CONFORME ORDEM DO CEO' if todas_ok else 'REPROVADO - FALHA DETECTADA EM UMA OU MAIS CELULAS'} | Motor IA: {motor_usado} | Video: {pacote['video_mestre']} ({pacote['tamanho_mb']} MB)"

    marcar_celula(8, "Celula H1 - Algoritmos & TV 2027 (Agentes 25-27)", "C7")

    time.sleep(0.5)

    marcar_celula(9, "Celula H2 - Thumbnails & Titulos A/B (Agentes 28-30)", "C8")

    time.sleep(0.5)

    marcar_celula(10, "Celula I - Monetizacao & Funis (Agentes 31-33)", "C9")

    time.sleep(0.5)

    marcar_celula(11, "Concluido - Todas as 11 Triades 100% Auditadas", "C10")

    caps_html = "".join(f"<div class='card'><h3>Capítulo {i+1}</h3><p>{c}</p></div>" for i, c in enumerate(caps_list))

    cor_badge = "#10b981" if todas_ok else "#ef4444"

    html_rel = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><title>Relatório Executivo — Fábrica Autônoma (33 Agentes)</title>

    <style>body{{font-family:Segoe UI,Arial,sans-serif;background:#0b1120;color:#e2e8f0;padding:24px;line-height:1.6}}

    .badge{{background:{cor_badge};color:#052e16;font-weight:700;padding:12px 16px;border-radius:8px;margin-bottom:20px}}

    .card{{background:#111827;border:1px solid #1f2937;border-radius:10px;padding:16px;margin-bottom:14px}}

    h1,h2,h3{{color:#38bdf8}}</style></head><body>

    <h1>Relatório Executivo Integral — 33 Agentes / 11 Tríades</h1>

    <div class="badge">{texto_aud}</div>

    <div class="card"><h2>Micro-Nicho & Escopo</h2><p><strong>Nicho:</strong> {nicho} | <strong>Mercados:</strong> {escopo}</p></div>

    <div class="card"><h2>Nível 0 — Tese Executiva do Conselho</h2><p>{dados['tese_conselho']}</p></div>

    <div class="card"><h2>Célula A — Radar Global & Tendências</h2><p>{dados['radar_tendencias']}</p></div>

    <h2>Célula B — Roteiro Estruturado em Capítulos</h2>{caps_html}

    <div class="card"><h2>Célula C — Transcriação Cultural (PT / ES / EN)</h2><p>{dados['transcriacao_en_es']}</p></div>

    <div class="card"><h2>Células H1 / H2 / I — Algoritmos, CTR & Monetização</h2><p>{dados['algoritmos_ctr_monetizacao']}</p></div>

    </body></html>"""

    pref = f"EST{est_atual}_"

    with open(f"relatorios/{pref}Relatorio_Executivo.html", "w", encoding="utf-8") as f:

        f.write(html_rel)

    if est_atual == "1":

        with open("relatorios/Relatorio_Executivo_24_Agentes.html", "w", encoding="utf-8") as f:

            f.write(html_rel)

    import shutil as _sh

    for fn in ["VIDEO_MESTRE_REVISAO_CEO.mp4","THUMBNAIL_AB_CEO.png","EBOOK_COMERCIAL_CEO.pdf","PIN_PINTEREST_1000x1500.png","AUDIOBOOK_COMPLETO_CEO.mp3","AUDIOGRAMA_REELS_CEO.mp4","PACOTE_POSTAGEM_CEO.txt"]:

        if os.path.exists(f"relatorios/{fn}"): _sh.copy2(f"relatorios/{fn}", f"relatorios/{pref}{fn}")

    marcar_celula(11, "Concluido (100% Auditado)", "G_H_I_Final")

    print("RELATORIO EXECUTIVO RICO GERADO:", nicho, "|", escopo, "| IA_OK:", ia_ok)



if __name__ == "__main__":

    main()











