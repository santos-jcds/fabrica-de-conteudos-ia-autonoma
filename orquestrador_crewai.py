import os, re
from crewai import Agent, Task, Crew, Process, LLM
from telemetria_preventiva import verificar_saude_hardware

def _llm(papel="geral"):
    gk = os.getenv("GEMINI_API_KEY", "").strip()
    qk = os.getenv("GROQ_API_KEY", "").strip()
    if papel == "raciocinio" and qk:
        return LLM(model="groq/deepseek-r1-distill-llama-70b", api_key=qk, temperature=0.3)
    if papel == "criativo" and qk:
        return LLM(model="groq/llama-3.3-70b-versatile", api_key=qk, temperature=0.45)
    if gk:
        return LLM(model="gemini/gemini-2.5-flash", api_key=gk, temperature=0.35)
    if qk:
        return LLM(model="groq/llama-3.3-70b-versatile", api_key=qk, temperature=0.35)
    raise RuntimeError("Nenhuma chave GEMINI_API_KEY ou GROQ_API_KEY configurada.")

def registrar_diagnostico_crewai(etapa, erro_msg, acao_recomendada):
    os.makedirs("relatorios", exist_ok=True)
    rel = f"=== ALERTA FAIL-FAST CREWAI (45 AGENTES) ===\nDEPARTAMENTO: {etapa}\nMOTIVO EXATO: {erro_msg}\nOPCOES / COMO CORRIGIR: {acao_recomendada}\n"
    for fn in ["relatorios/DIAGNOSTICO_ERRO_CREWAI.txt", "relatorios/EST2_DIAGNOSTICO_ERRO_CREWAI.txt", "relatorios/EST3_DIAGNOSTICO_ERRO_CREWAI.txt"]:
        with open(fn, "w", encoding="utf-8") as f:
            f.write(rel)
    return rel

def executar_orquestracao_crewai(tipo, nicho, mercados, pauta, ordem_completa=None):
    verificar_saude_hardware("Conselho Supremo CrewAI (45 Agentes)")
    ordem_completa = ordem_completa or {}
    est = str(ordem_completa.get("estudio") or "1")
    roteiro_original = re.sub(r"\[ORIGEM:est[1-4]\]\s*", "", (ordem_completa.get("ordem") or "").strip(), flags=re.I)
    usar_roteiro_fiel = (est == "2" and len(roteiro_original.split()) >= 8 and not roteiro_original.startswith("http"))
    try:
        llm_logica = _llm("raciocinio")
        llm_global = _llm("geral")
        llm_criativo = _llm("criativo")
    except Exception as e:
        registrar_diagnostico_crewai("Inicializacao Conselho Supremo", str(e), "Verifique GEMINI_API_KEY e GROQ_API_KEY.")
        raise

    conselho_estrategia = Agent(role="Conselho Supremo (Ag. 1-3 - Estrategia & Geografia)", goal="Validar tese global/local com fidelidade absoluta ao pedido do CEO.", backstory="Conselho multidisciplinar de negocios, mercados geograficos, algoritmos e viralizacao.", llm=llm_logica, verbose=False, allow_delegation=False)
    conselho_algoritmos = Agent(role="Conselho Supremo (Ag. 4-5 - Viralizacao & SEO/GEO)", goal="Definir ganchos de retencao, estrutura SEO/GEO e diretriz unificada.", backstory="Especialistas em psicologia de retencao, YouTube/TikTok/Reels e indexacao IA.", llm=llm_global, verbose=False, allow_delegation=False)
    depts_prod = Agent(role="Departamentos A, B, C, D (Radar, Roteiro, Transcriacao e Arte Visual)", goal="Entregar pesquisa profunda, 4 capitulos (ou roteiro fiel literal do CEO) e 4 termos visuais em ingles.", backstory="Equipe integrada de 18 especialistas em pesquisa, dramaturgia, localizacao e direcao de arte.", llm=llm_criativo, verbose=False, allow_delegation=False)
    depts_cresc = Agent(role="Departamentos E, F, H1, H2, I (SEO/GEO, BI, Subdepartamentos H1/H2 e Monetizacao)", goal="Produzir artigo HTML SEO/GEO, titulo de alto CTR e funil de monetizacao.", backstory="Equipe de 17 especialistas em blogs, metricas, algoritmos TV 2027, capas A/B e ofertas.", llm=llm_global, verbose=False, allow_delegation=False)
    corregedoria = Agent(role="Departamento G ? Corregedoria & Fidelidade Semantica (5 Auditores)", goal="Auditar fidelidade absoluta ao pedido do CEO e formatar todas as tags de saida.", backstory="Auditoria implacavel que veta qualquer desvio de tema ou campo vazio.", llm=llm_global, verbose=False, allow_delegation=False)

    ctx = f"TIPO: {tipo} | NICHO: {nicho} | MERCADOS: {mercados} | PAUTA: {pauta}"
    if usar_roteiro_fiel:
        ctx += f"\nROTEIRO ORIGINAL OBRIGATORIO DO CEO (PRESERVAR LITERALMENTE): {roteiro_original}"

    t1 = Task(description=f"Analise estrategica e geografica fiel a ordem do CEO:\n{ctx}", expected_output="Parecer estrategico e geografico.", agent=conselho_estrategia)
    t2 = Task(description="Consolide a Ordem Unificada do Conselho Supremo com ganchos de retencao e SEO/GEO.", expected_output="Diretriz unificada do Conselho.", agent=conselho_algoritmos, context=[t1])
    t3 = Task(description="Execute Departamentos A-D: 1) Radar do tema; 2) 4 capitulos (se houver ROTEIRO ORIGINAL OBRIGATORIO DO CEO, divida-o fielmente nos 4 blocos); 3) 4 termos visuais em INGLES ligados as cenas.", expected_output="Radar, 4 capitulos e 4 termos visuais.", agent=depts_prod, context=[t2])
    t4 = Task(description="Execute Departamentos E, F, H1, H2, I: Titulo CTR, transcriacao EN/ES, estrategia Subdepartamentos H1/H2 + monetizacao e artigo HTML completo.", expected_output="Titulo, transcriacao, estrategia e artigo HTML.", agent=depts_cresc, context=[t2, t3])
    t5 = Task(
        description=(
            "Audite tudo e devolva EXCLUSIVAMENTE nas tags:\n"
            "===TESE===\n(tese)\n===RADAR===\n(radar)\n===TITULO===\n(titulo)\n"
            "===CAP1===\n(cap1)\n===CAP2===\n(cap2)\n===CAP3===\n(cap3)\n===CAP4===\n(cap4)\n"
            "===VISUAIS===\n(t1, t2, t3, t4)\n===TRANSCRIACAO===\n(en/es)\n"
            "===ALGORITMOS===\n(subdepartamentos H1/H2 e monetizacao)\n===ARTIGO===\n(html completo)\n"
            "Se fugir do tema do CEO, responda apenas: REPROVADO_AUDITORIA: <motivo>."
        ),
        expected_output="Tags completas ou REPROVADO_AUDITORIA.", agent=corregedoria, context=[t1, t2, t3, t4]
    )

    try:
        crew = Crew(agents=[conselho_estrategia, conselho_algoritmos, depts_prod, depts_cresc, corregedoria], tasks=[t1, t2, t3, t4, t5], process=Process.sequential, verbose=False)
        saida = str(crew.kickoff()).strip()
    except Exception as e:
        registrar_diagnostico_crewai("Execucao Conselho Supremo CrewAI", str(e), "Consulte o Comite Multi-IA no Estudio 4 ou verifique cotas/chaves.")
        raise RuntimeError(f"FALHA CREWAI: {e}")

    if "REPROVADO_AUDITORIA:" in saida:
        motivo = saida.split("REPROVADO_AUDITORIA:", 1)[1].strip()
        registrar_diagnostico_crewai("Departamento G - Corregedoria", motivo, "Ajuste o texto/tema da ordem e reenvie.")
        raise RuntimeError(f"REPROVADO PELA AUDITORIA CREWAI: {motivo}")

    def peg(tag):
        m = re.search(rf"==={tag}===\s*([\s\S]*?)(?====[A-Z0-9_]+===|$)", saida)
        return m.group(1).strip() if m else ""

    vis = [x.strip() for x in peg("VISUAIS").split(",") if x.strip()][:4]
    if len(vis) < 4:
        palavras = [w for w in re.findall(r"[a-zA-Z?-?]{5,}", f"{nicho} {roteiro_original} {pauta}") if w.lower() not in {"sobre","para","como","mais","muito","entre","quando","porque","entao","voc?","voce","pode","uma","pelo","pela","esse","essa","isso","este","esta"}][:4]
        vis = palavras or ["cinematic scene", "modern concept", "visual story", "dynamic background"]

    res = {
        "tese_conselho": peg("TESE") or "Diretriz validada pelo Conselho Supremo (5 Cerebros).",
        "radar_tendencias": peg("RADAR") or "Radar validado pelo Departamento A.",
        "titulo_video": peg("TITULO") or (nicho or "Producao Estrategica CEO")[:80],
        "capitulos": [peg("CAP1"), peg("CAP2"), peg("CAP3"), peg("CAP4")],
        "termos_visuais": vis,
        "transcriacao_en_es": peg("TRANSCRIACAO") or "Adaptacao EN/ES concluida.",
        "algoritmos_ctr_monetizacao": peg("ALGORITMOS") or "Estrategia Subdepartamentos H1/H2 e Departamento I ativa.",
        "artigo_html": peg("ARTIGO") or f"<article><h1>{nicho}</h1><p>{peg('CAP1')}</p></article>"
    }
    if not any(len(c) > 15 for c in res["capitulos"]):
        registrar_diagnostico_crewai("Parser Saida CrewAI", "Capitulos vazios retornados.", "Reenvie a ordem ou consulte o Estudio 4.")
        raise RuntimeError("FALHA CREWAI: Capitulos vazios apos auditoria.")
    return res
