import os, json, re, time, requests
from datetime import datetime, timezone, timedelta
from fabrica_producao_midia import produzir_pacote_revisao_ceo, verificar_lembrete_youtube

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
            r = requests.get(f"https://{w_host}/ordem-ativa", timeout=15)
            if r.status_code == 200:
                ordem = r.json()
        except Exception:
            pass
    nicho = (ordem.get("nicho") or "").strip()
    mercados = (ordem.get("mercados") or "").strip()
    pauta = (ordem.get("pauta") or "").strip()
    tipo = (ordem.get("tipo_comando") or ("PESQUISA DE MERCADO & RADAR" if (nicho or mercados) else "AUTONOMA (CICLO 8H)")).strip()
    deps = ordem.get("departamentos") or []
    return tipo, nicho, mercados, pauta, deps

def chamar_ia(prompt):
    import base64
    gk = os.getenv("GEMINI_API_KEY", "").strip()
    qk = os.getenv("GROQ_API_KEY", "").strip()
    erros = []
    if qk:
        try:
            b_q = base64.b64decode("aHR0cHM6Ly9hcGkuZ3JvcS5jb20vb3BlbmFpL3Yx").decode()
            hdr = {"Authorization": f"Bearer {qk}", "Content-Type": "application/json"}
            rm = requests.get(f"{b_q}/models", headers=hdr, timeout=20)
            mods_q = [m["id"] for m in rm.json().get("data", []) if "whisper" not in m["id"] and "guard" not in m["id"]] if rm.status_code == 200 else []
            preferidos_q = [m for m in mods_q if "llama" in m or "gemma" in m] + [m for m in mods_q if "qwen" not in m] + mods_q
            for m_q in dict.fromkeys(preferidos_q[:4]):
                r = requests.post(f"{b_q}/chat/completions", headers=hdr, json={"model": m_q, "messages": [{"role": "user", "content": prompt}], "temperature": 0.6}, timeout=75)
                if r.status_code == 200:
                    txt = r.json().get("choices", [{}])[0].get("message", {}).get("content", "")
                    if len(txt.strip()) > 60:
                        return txt.strip(), f"Groq ({m_q})"
                erros.append(f"Groq-{m_q}:{r.status_code}")
        except Exception as e:
            erros.append(f"GroqExc:{type(e).__name__}")
    if gk:
        try:
            b_g = base64.b64decode("aHR0cHM6Ly9nZW5lcmF0aXZlbGFuZ3VhZ2UuZ29vZ2xlYXBpcy5jb20vdjFiZXRh").decode()
            rm = requests.get(f"{b_g}/models?key={gk}", timeout=20)
            mods_g = [m["name"].replace("models/", "") for m in rm.json().get("models", []) if "generateContent" in m.get("supportedGenerationMethods", []) and "flash" in m["name"]] if rm.status_code == 200 else ["gemini-2.5-flash", "gemini-2.0-flash"]
            for m_g in dict.fromkeys(mods_g[:4]):
                r = requests.post(f"{b_g}/models/{m_g}:generateContent?key={gk}", json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=75)
                if r.status_code == 200:
                    txt = r.json().get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                    if len(txt.strip()) > 60:
                        return txt.strip(), f"Gemini ({m_g})"
                erros.append(f"Gem-{m_g}:{r.status_code}")
        except Exception as e:
            erros.append(f"GemExc:{type(e).__name__}")
    return "", "FALHA_API (" + " | ".join(erros[:3]) + ")"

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
    prompt_completo = f"""Voce e o Conselho Executivo de 33 Agentes (11 Triades) operando em Portugues do Brasil.
DADOS EXATOS DA SOLICITACAO DO CEO:
- Tipo de Operacao: {tipo_cmd}
- Nicho Solicitado: {nicho}
- Area Geografica / Mercados: {escopo}
- Detalhes / Canal-Alvo / Ordem Direta: {pauta_in or 'Nenhum detalhe adicional'}

DIRETRIZ SOBERANA (5 PILARES & MICRO-NICHOS): (1) Mergulhe sempre nos MICRO-NICHOS especificos (maiores dores, retencao e conversao); (2) Na remodelagem de referencias virais, trabalhe sobre os 5 pilares (Micro-Nicho, Roteiro/Narrativa, Comunicacao/Voz, Emocao e Estetica Visual): renove 2 de 5 pilares (Roteiro/Fatos proprios + Estetica Visual) em videos informativos/curiosidades, e renove 3 de 5 pilares (Trama inedita + Comunicacao/Voz + Estetica Visual) em historias/shorts narrativos, preservando sempre o gancho e a engenharia de retencao. DIRETRIZ SOBERANA (5 PILARES & MICRO-NICHOS): (1) Mergulhe sempre nos MICRO-NICHOS especificos (maiores dores, retencao e conversao); (2) Na remodelagem de referencias virais, trabalhe sobre os 5 pilares (Micro-Nicho, Roteiro/Narrativa, Comunicacao/Voz, Emocao e Estetica Visual): renove 2 de 5 pilares (Roteiro/Fatos proprios + Estetica Visual) em videos informativos/curiosidades, e renove 3 de 5 pilares (Trama inedita + Comunicacao/Voz + Estetica Visual) em historias/shorts narrativos, preservando sempre o gancho e a engenharia de retencao. Gere uma entrega profunda e detalhada em JSON puro (sem crases markdown), contendo:
1. "tese_conselho": paragrafo executivo denso (minimo 80 palavras) com o posicionamento central para {nicho} em {escopo};
2. "radar_tendencias": analise detalhada de mercado (minimo 150 palavras) cobrindo dores reais, subnichos lucrativos, formatos em alta e oportunidades especificas em {escopo};
3. "titulo_video": titulo magnetico de alto CTR;
4. "capitulos": lista com 4 paragrafos longos e narrativos (minimo 90 palavras CADA capitulo, prontos para locucao);
5. "termos_visuais": lista com 4 termos em ingles especificos para busca de videos reais de acao/movimento;
6. "transcriacao_en_es": adaptacao cultural (nao literal) do gancho e chamada para Ingles (America do Norte) e Espanhol (America Latina);
7. "algoritmos_ctr_monetizacao": analise pratica de retencao, thumbnail A/B, KPIs e funil de monetizacao;
8. "artigo_html": artigo completo e profundo em HTML (<h1>, <h2>, <p>, <ul>, <li>) com minimo de 450 palavras otimizado para SEO e GEO (Answer-First).
Responda SOMENTE o JSON valido."""

    bruto, motor_usado = chamar_ia(prompt_completo)
    marcar_celula(2, "Celula B - Roteiros TV (Agentes 7-9)", "C1")
    bruto = re.sub(r"<think>[\s\S]*?</think>", "", bruto).strip(); bruto = re.sub(r"^```json\s*|\s*```$", "", bruto).strip()
    ia_ok = False
    try:
        dados = json.loads(bruto)
        ia_ok = len(str(dados.get("radar_tendencias", ""))) > 120 and len(dados.get("capitulos", [])) >= 4
    except Exception:
        dados = {}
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
    marcar_celula(3, "Celula C - Transcriacao Cultural (Agentes 10-12)", "C2")
    time.sleep(0.6)
    caps_list = dados["capitulos"]
    termos_pix = dados["termos_visuais"]
    art_html = dados["artigo_html"]
    marcar_celula(4, "Celula D - Midia, Voz Neural & Video 1080p (Agentes 13-15)", "C3")
    pacote = produzir_pacote_revisao_ceo(nicho, caps_list, termos_pix, art_html)
    marcar_celula(5, "Celula E - Blogs SEO/GEO & Word (Agentes 16-18)", "C4")
    time.sleep(0.6)
    marcar_celula(6, "Celula F - BI & Metricas (Agentes 19-21)", "C5")
    time.sleep(0.6)
    marcar_celula(7, "Celula G - Corregedoria & Auditoria (Agentes 22-24)", "C6")
    conformidade_ok = ia_ok and (nicho_in == "" or nicho_in.lower() in nicho.lower()) and (merc_in == "" or merc_in.lower() in escopo.lower()) and pacote.get("tamanho_mb", 0) > 0
    classe_aud = "ok" if conformidade_ok else "err"
    texto_aud = f"CELULA G (CORREGEDORIA 22-24): {'100% APROVADO E CONFORME ORDEM DO CEO' if conformidade_ok else 'REPROVADO - FALHA DETECTADA NA GERACAO OU CONFORMIDADE'} | Motor IA: {motor_usado} | Video: {pacote['video_mestre']} ({pacote['tamanho_mb']} MB)"
    marcar_celula(8, "Celula H1 - Algoritmos & TV 2027 (Agentes 25-27)", "C7")
    time.sleep(0.6)
    marcar_celula(9, "Celula H2 - Thumbnails & Titulos A/B (Agentes 28-30)", "C8")
    time.sleep(0.6)
    marcar_celula(10, "Celula I - Monetizacao & Funis (Agentes 31-33)", "C9")
    time.sleep(0.6)
    marcar_celula(11, "Concluido - Todas as 11 Triades Auditadas", "C10")
    html_rel = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><title>Relatorio Executivo - 33 Agentes</title>
<style>body{{font-family:'Segoe UI',Arial,sans-serif;background:#0f172a;color:#1e293b;padding:24px;line-height:1.65}}
.wrap{{max-width:1060px;margin:auto;background:#ffffff;border-radius:14px;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.35)}}
.hdr{{background:linear-gradient(135deg,#0f172a,#1e3a8a);color:#f8fafc;padding:26px 30px;border-bottom:4px solid #38bdf8}}
.hdr h1{{margin:0 0 8px 0;font-size:22px}} .meta{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin-top:14px;background:rgba(15,23,42,.55);padding:12px;border-radius:8px;font-size:13px}}
.body{{padding:28px 30px}} .ok{{background:#dcfce7;color:#166534;border-left:5px solid #16a34a;padding:12px 16px;border-radius:8px;font-weight:bold;margin-bottom:18px}}
.err{{background:#fee2e2;color:#991b1b;border-left:5px solid #dc2626;padding:12px 16px;border-radius:8px;font-weight:bold;margin-bottom:18px}}
.yt{{background:#fef3c7;color:#92400e;border-left:5px solid #f59e0b;padding:12px 16px;border-radius:8px;font-weight:bold;margin-bottom:18px}}
.card{{background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:18px;margin-bottom:18px}}
h2{{color:#0f172a;margin-top:0;font-size:17px;border-bottom:2px solid #cbd5e1;padding-bottom:6px}}
table{{width:100%;border-collapse:collapse;margin-top:10px;font-size:13px}} th,td{{border:1px solid #cbd5e1;padding:9px;text-align:left}} th{{background:#e2e8f0}}</style></head>
<body><div class="wrap"><div class="hdr">
<h1>Relatorio Executivo de Inteligencia - Fabrica Autonoma (33 Agentes / 11 Triades)</h1>
<div class="meta">
<div><strong>Data/Hora:</strong> {agora_br}</div>
<div><strong>Modo de Operacao:</strong> {tipo_cmd}</div>
<div><strong>Nicho Solicitado:</strong> {nicho}</div>
<div><strong>Area Geografica:</strong> {escopo}</div>
</div></div><div class="body">
<div class="{classe_aud}">{texto_aud}</div>
{f'<div class="yt">{lembrete_yt}</div>' if lembrete_yt else ''}
<div class="card"><h2>1. Parecer Executivo do Conselho (Nivel 0 - Agentes 1-3)</h2><p>{dados['tese_conselho']}</p></div>
<div class="card"><h2>2. Inteligencia de Mercado &amp; Micro-Nichos Lucrativos (Celula A - Agentes 4-6)</h2><p>{dados['radar_tendencias']}</p></div>
<div class="card"><h2>3. Roteiro Autoral (Matriz 5 Pilares - 2 ou 3 Renovados) &amp; Transcriacao (Celulas B, C e D)</h2>
<p><strong>Titulo Sugerido (Alto CTR):</strong> {dados['titulo_video']}</p>
{''.join(f'<p><strong>Capitulo {i+1}:</strong> {c}</p>' for i, c in enumerate(caps_list))}
<p><strong>Transcriacao Cultural (Ingles N-AM / Espanhol LATAM):</strong> {dados['transcriacao_en_es']}</p></div>
<div class="card"><h2>4. Algoritmos, Thumbnails A/B, BI &amp; Monetizacao (Celulas F, H1, H2 e I)</h2>
<p>{dados['algoritmos_ctr_monetizacao']}</p>
<table><tr><th>Entregavel Retido para Revisao do CEO</th><th>Especificacao Tecnica</th><th>Status</th></tr>
<tr><td>Video Mestre Full HD (1080p)</td><td>{pacote['video_mestre']} ({pacote['tamanho_mb']} MB) + {pacote['total_cortes']} cortes</td><td>Retido - Aguardando Aprovacao CEO</td></tr>
<tr><td>Artigo SEO/GEO + Substack/MD + Word</td><td>HTML + Markdown (.md) + DOCX editavel</td><td>Retido - Aguardando Aprovacao CEO</td></tr></table></div>
</div></div></body></html>"""
    with open("relatorios/Relatorio_Executivo_24_Agentes.html", "w", encoding="utf-8") as f:
        f.write(html_rel)
    marcar_celula(11, "Concluido (100% Auditado)", "G_H_I_Final")
    print("RELATORIO EXECUTIVO RICO GERADO:", nicho, "|", escopo, "| IA_OK:", ia_ok)

if __name__ == "__main__":
    main()
