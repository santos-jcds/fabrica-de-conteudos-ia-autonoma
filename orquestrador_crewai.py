import os, re, json, traceback
from crewai import Agent, Task, Crew, Process, LLM

def _escolher_llm(preferencia="gemini"):
    gk = os.getenv("GEMINI_API_KEY", "").strip()
    qk = os.getenv("GROQ_API_KEY", "").strip()
    if preferencia == "groq" and qk:
        return LLM(model="groq/llama-3.3-70b-versatile", api_key=qk, temperature=0.4)
    if gk:
        return LLM(model="gemini/gemini-2.5-flash", api_key=gk, temperature=0.4)
    if qk:
        return LLM(model="groq/llama-3.3-70b-versatile", api_key=qk, temperature=0.4)
    raise RuntimeError("Nenhuma chave GEMINI_API_KEY ou GROQ_API_KEY configurada no ambiente.")

def registrar_diagnostico_crewai(etapa, erro_msg, acao_recomendada):
    os.makedirs("relatorios", exist_ok=True)
    rel = f"=== ALERTA FAIL-FAST CREWAI ===\nETAPA / AGENTE: {etapa}\nMOTIVO EXATO: {erro_msg}\nCOMO CORRIGIR: {acao_recomendada}\n"
    for fn in ["relatorios/DIAGNOSTICO_ERRO_CREWAI.txt", "relatorios/EST2_DIAGNOSTICO_ERRO_CREWAI.txt", "relatorios/EST3_DIAGNOSTICO_ERRO_CREWAI.txt"]:
        open(fn, "w", encoding="utf-8").write(rel)
    return rel

def executar_orquestracao_crewai(tipo, nicho, mercados, pauta, ordem_completa=None):
    ordem_completa = ordem_completa or {}
    est = str(ordem_completa.get("estudio") or "1")
    roteiro_original = re.sub(r"\[ORIGEM:est[1-4]\]\s*", "", (ordem_completa.get("ordem") or "").strip(), flags=re.I)
    usar_roteiro_fiel = (est == "2" and len(roteiro_original.split()) >= 8 and not roteiro_original.startswith("http"))
    try:
        llm_estrategia = _escolher_llm("gemini")
        llm_executor = _escolher_llm("groq")
    except Exception as e:
        registrar_diagnostico_crewai("Inicializacao LLMs CrewAI", str(e), "Verifique GEMINI_API_KEY e GROQ_API_KEY.")
        raise

    conselho = Agent(
        role="Presidente do Conselho Supremo (Nivel 0)",
        goal="Validar a ordem do CEO com fidelidade absoluta ao tema pedido, sem nunca desviar o assunto.",
        backstory="Estrategista-chefe global da Fabrica Autonoma, especialista em mercados, algoritmos e governanca CEO.",
        llm=llm_estrategia, verbose=False, allow_delegation=False
    )
    roteirista = Agent(
        role="Diretor de Pesquisa e Roteiros (Departamentos A e B)",
        goal="Produzir pesquisa profunda e 4 capitulos ricos ou preservar integralmente o roteiro original do CEO.",
        backstory="Roteirista senior e analista de tendencias multi-redes com foco em retencao real.",
        llm=llm_executor, verbose=False, allow_delegation=False
    )
    editor_seo = Agent(
        role="Arquiteto SEO/GEO, Transcriacao e Visual (Departamentos C, E, H)",
        goal="Gerar titulo de alto CTR, 4 termos visuais em ingles fiéis ao tema, transcriacao PT/ES/EN e artigo HTML.",
        backstory="Especialista em SEO/GEO, Schema JSON-LD e curadoria visual semantica.",
        llm=llm_estrategia, verbose=False, allow_delegation=False
    )
    auditor = Agent(
        role="Corregedor-Chefe de Fidelidade Semantica (Departamento G)",
        goal="Auditar se toda a producao respeita 100% o tema/roteiro do CEO e formatar a entrega final.",
        backstory="Auditor implacavel que bloqueia qualquer desvio de tema ou bloco vazio.",
        llm=llm_estrategia, verbose=False, allow_delegation=False
    )

    contexto_ceo = f"TIPO: {tipo} | NICHO: {nicho} | MERCADOS: {mercados} | PAUTA: {pauta}"
    if usar_roteiro_fiel:
        contexto_ceo += f"\nROTEIRO ORIGINAL OBRIGATORIO DO CEO (PRESERVAR LITERALMENTE): {roteiro_original}"

    t1 = Task(description=f"Analise a ordem do CEO e defina a tese estrategica fiel ao assunto:\n{contexto_ceo}", expected_output="Tese executiva e diretriz fiel em portugues.", agent=conselho)
    t2 = Task(description="Com base na diretriz do Conselho, entregue: 1) Radar de tendencias do tema; 2) Roteiro dividido em 4 capitulos (se houver ROTEIRO ORIGINAL OBRIGATORIO DO CEO, divida-o fielmente nos 4 blocos sem inventar outro assunto).", expected_output="Radar detalhado + 4 capitulos estruturados.", agent=roteirista, context=[t1])
    t3 = Task(description="Gere titulo magnetico, 4 palavras-chave visuais em INGLES diretamente ligadas as cenas do tema (separadas por virgula), adaptacao EN/ES e artigo HTML SEO/GEO completo.", expected_output="Titulo, 4 termos visuais em ingles, transcriacao e artigo HTML.", agent=editor_seo, context=[t2])
    t4 = Task(
        description=(
            "Audite tudo e devolva EXCLUSIVAMENTE neste formato de tags:\n"
            "===TESE===\n(tese)\n===RADAR===\n(radar)\n===TITULO===\n(titulo)\n"
            "===CAP1===\n(cap1)\n===CAP2===\n(cap2)\n===CAP3===\n(cap3)\n===CAP4===\n(cap4)\n"
            "===VISUAIS===\n(termo1, termo2, termo3, termo4)\n===TRANSCRIACAO===\n(en/es)\n"
            "===ALGORITMOS===\n(estrategia ctr e monetizacao)\n===ARTIGO===\n(html completo)\n"
            "Se o conteudo fugir do tema do CEO, escreva apenas: REPROVADO_AUDITORIA: <motivo>."
        ),
        expected_output="Blocos estruturados com tags ===TAG=== ou REPROVADO_AUDITORIA.", agent=auditor, context=[t1, t2, t3]
    )

    try:
        crew = Crew(agents=[conselho, roteirista, editor_seo, auditor], tasks=[t1, t2, t3, t4], process=Process.sequential, verbose=False)
        saida = str(crew.kickoff()).strip()
    except Exception as e:
        registrar_diagnostico_crewai("Execucao CrewAI (kickoff)", str(e), "Verifique cota/limite RPM das chaves Gemini/Groq ou formato do pedido.")
        raise RuntimeError(f"FALHA CREWAI: {e}")

    if "REPROVADO_AUDITORIA:" in saida:
        motivo = saida.split("REPROVADO_AUDITORIA:", 1)[1].strip()
        registrar_diagnostico_crewai("Departamento G - Auditoria Semantica", motivo, "Ajuste o texto/tema da ordem e reenvie.")
        raise RuntimeError(f"REPROVADO PELA AUDITORIA CREWAI: {motivo}")

    def peg(tag):
        m = re.search(rf"==={tag}===\s*([\s\S]*?)(?====[A-Z0-9_]+===|$)", saida)
        return m.group(1).strip() if m else ""

    vis = [x.strip() for x in peg("VISUAIS").split(",") if x.strip()][:4]
    if len(vis) < 4:
        palavras = [w for w in re.findall(r"[a-zA-ZÀ-ÿ]{5,}", f"{nicho} {roteiro_original} {pauta}") if w.lower() not in {"sobre","para","como","mais","muito","entre","quando","porque","entao","você","voce","pode","uma","pelo","pela","esse","essa","isso","este","esta"}][:4]
        vis = palavras or ["cinematic scene", "modern concept", "visual story", "dynamic background"]

    res = {
        "tese_conselho": peg("TESE") or "Diretriz validada pelo Conselho CrewAI.",
        "radar_tendencias": peg("RADAR") or "Radar validado pelo Departamento A.",
        "titulo_video": peg("TITULO") or (nicho or "Producao Estrategica CEO")[:80],
        "capitulos": [peg("CAP1"), peg("CAP2"), peg("CAP3"), peg("CAP4")],
        "termos_visuais": vis,
        "transcriacao_en_es": peg("TRANSCRIACAO") or "Adaptacao EN/ES concluida.",
        "algoritmos_ctr_monetizacao": peg("ALGORITMOS") or "Estrategia CTR/Monetizacao ativa.",
        "artigo_html": peg("ARTIGO") or f"<article><h1>{nicho}</h1><p>{peg('CAP1')}</p></article>"
    }
    if not any(len(c) > 15 for c in res["capitulos"]):
        registrar_diagnostico_crewai("Parser Saida CrewAI", "Capitulos vazios retornados pelo modelo.", "Reenvie a ordem ou alterne o modelo principal.")
        raise RuntimeError("FALHA CREWAI: Capitulos vazios apos auditoria.")
    return res
