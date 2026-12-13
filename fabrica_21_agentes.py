import os, json, time
from datetime import datetime
import pandas as pd
from crewai import Agent, Task, Crew, Process, LLM
from duckduckgo_search import DDGS
os.makedirs("relatorios", exist_ok=True)
os.makedirs("saidas_json", exist_ok=True)
MODO_EXECUCAO = os.getenv("MODO_EXECUCAO", "AUTONOMO_24_7")
PAUTA_CEO = os.getenv("PAUTA_CEO", "").strip()
NICHO_CEO = os.getenv("NICHO_CEO", "Tecnologia, Inteligencia Artificial e Produtividade").strip()
IDIOMAS_ALVO = os.getenv("IDIOMAS_ALVO", "PT-BR, ES, EN").strip()
FORMATO_ALVO = os.getenv("FORMATO_ALVO", "Video Longo (15-17 min) + Video Medio (8-10 min) + Cortes (16:9 e 9:16) + Blog SEO/GEO").strip()
NIVEL_MARCHA = int(os.getenv("NIVEL_MARCHA", "1"))
PRIORIDADE = "HIGH (COMANDO SUPREMO DO CEO)" if PAUTA_CEO else "NORMAL (CICLO AUTONOMO 24/7)"
DATA_ATUAL = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
groq_key = os.getenv("GROQ_API_KEY", "").strip()
llm = LLM(model="gemini/gemini-3.5-flash-lite", api_key=gemini_key, temperature=0.4) if gemini_key else LLM(model="groq/llama-3.3-70b-versatile", api_key=groq_key, temperature=0.4)
dominios_bloqueados = ("globo.com", "g1.globo", "uol.com.br", "folha.uol", "estadao.com.br", "cnnbrasil", "cnn.com", "bbc.com", "nytimes.com", "r7.com", "terra.com.br", "ig.com.br", "metropoles.com", "band.uol", "sbt.com.br", "recordtv", "elpais.com", "clarin.com", "infobae.com", "forbes.com")
tema_pesquisa = PAUTA_CEO if PAUTA_CEO else f"Tendencias e ferramentas praticas em {NICHO_CEO} 2026"
brutos = DDGS().text(tema_pesquisa, max_results=16)
fontes_reais = [{"Fonte": x.get("title", ""), "Link": x.get("href", ""), "Dados Coletados": x.get("body", "")} for x in brutos if not any(d in x.get("href", "").lower() for d in dominios_bloqueados)][:8]
ag1_ceo_op = Agent(role="Agente 1 - Diretor Executivo de Estrategia e Negocios (CEO Operacional)", goal="Definir prioridades de nicho, equilibrio entre idiomas (PT-BR, ES, EN) e obedecer prioridade HIGH quando houver pauta do CEO.", backstory="Lider estrategico subordinado diretamente ao CEO humano.", llm=llm, verbose=True)
ag2_cpo = Agent(role="Agente 2 - Diretor de Retencao, Produto e Audiencia (CPO)", goal="Definir ganchos psicologicos de retencao e combinacao semanal entre videos curtos (16:9 e 9:16), medios (8-10 min) e longos (15-17 min).", backstory="Especialista em retencao de audiencia no YouTube, Instagram e Facebook.", llm=llm, verbose=True)
ag3_coo = Agent(role="Agente 3 - Diretor de Qualidade, Risco e Eficiencia Tecnica (COO)", goal="Controlar orcamento gratuito (teto 65%-70%), NIVEL_MARCHA, trava anti-spam e compliance de marcacao de IA.", backstory="Guardiao da sustentabilidade financeira (custo R$ 0,00) e seguranca das Brand Accounts.", llm=llm, verbose=True)
ag4_auditor_a = Agent(role="Agente 4 - Auditor de Pauta e Controller (Fase A)", goal="Validar viabilidade do tema, confirmar ausencia de TVs/grandes portais e controlar saldo de tokens.", backstory="Auditor rigoroso do Protocolo da Triade.", llm=llm, verbose=True)
ag5_minerador = Agent(role="Agente 5 - Minerador de Dados Profundos (Fase A)", goal="Extrair fatos reais, metricas e angulos autenticos das fontes independentes coletadas.", backstory="Pesquisador investigativo focado em criadores independentes.", llm=llm, verbose=True)
ag6_seo_geo = Agent(role="Agente 6 - Arquiteto de SEO, GEO e Previsao de Lancamento (Fase A)", goal="Mapear palavras-chave, perguntas Answer-First (GEO) e gerar Previsao Estatistica de Lancamento.", backstory="Especialista em ranqueamento no Google, YouTube e respostas por IA.", llm=llm, verbose=True)
ag7_a_9_roteiro = Agent(role="Celula B (Agentes 7, 8 e 9) - Auditor de Continuidade, Diretor de Capitulo e Roteirista", goal="Estruturar roteiro modular detalhado (3-4 capitulos para longos 15-17 min; 2 capitulos para medios 8-10 min) com ficha de elenco (cast_list) coerente.", backstory="Triade narrativa que garante zero repeticao e ganchos fortes.", llm=llm, verbose=True)
ag10_a_12_idiomas = Agent(role="Celula C (Agentes 10, 11 e 12) - Auditor Linguistico e Transcriadores Nativos ES e EN", goal="Realizar transcriacao cultural autentica para Espanhol e Ingles, sem traducao literal.", backstory="Triade multicultural que adapta o roteiro mantendo a alma nativa de cada idioma.", llm=llm, verbose=True)
ag13_a_15_midia = Agent(role="Celula D (Agentes 13, 14 e 15) - Auditor de Sincronismo, Diretor de Arte Hibrido e Minerador de Cortes", goal="Definir mix hibrido (clipes reais Pixabay + imagens FLUX animadas) e selecionar 3-4 cortes virais (30-60s) em 16:9 e 9:16.", backstory="Triade audiovisual que garante zero tela estatica e coerencia voz/imagem.", llm=llm, verbose=True)
ag16_a_18_dist = Agent(role="Celula E (Agentes 16, 17 e 18) - Auditor de Schemas, Redator SEO/GEO e Estrategista Social", goal="Gerar artigo Answer-First + JSON-LD e agendar publicacoes respeitando obrigatoriamente a TRAVA ANTI-CANIBALIZACAO de 8 horas entre video medio e longo.", backstory="Triade de distribuicao que blinda contra competicao de impressoes e exige marcacao de IA.", llm=llm, verbose=True)
ag19_a_21_bi = Agent(role="Celula F (Agentes 19, 20 e 21) - Auditor de Metricas BI, Analista de Tracao e Estrategista de Retroalimentacao", goal="Avaliar desempenho ajustado pela idade da publicacao e retroalimentar o Conselho de Diretoria.", backstory="Triade de inteligencia de performance que fecha o ciclo de melhoria continua.", llm=llm, verbose=True)
tarefa_conselho = Task(description=f"Data: {DATA_ATUAL}. Modo: {MODO_EXECUCAO}. Prioridade: {PRIORIDADE}. Marcha: {NIVEL_MARCHA}. Nicho: {NICHO_CEO}. Pauta CEO: {PAUTA_CEO or 'Autonoma'}. Idiomas: {IDIOMAS_ALVO}. Conselho (Agentes 1, 2 e 3): definam o tema concreto escolhido hoje para producao, o objetivo de retencao, o orcamento tecnico e confirmem a trava de 8 horas entre video medio e longo.", expected_output="Relatorio detalhado da decisao do Conselho com tema escolhido e estrategia.", agent=ag1_ceo_op)
time.sleep(6)
tarefa_inteligencia = Task(description=f"Fontes reais coletadas: {json.dumps(fontes_reais, ensure_ascii=False)}. Celula A (Agentes 4, 5 e 6): listem os fatos reais extraidos dessas fontes, 5 palavras-chave principais, 3 perguntas diretas GEO (Answer-First) e a Previsao Estatistica de Lancamento (CTR esperado, retencao e tracao).", expected_output="Dossie completo com dados extraidos, SEO/GEO e Previsao Estatistica.", agent=ag6_seo_geo)
time.sleep(6)
tarefa_roteiro = Task(description="Celula B (Agentes 7, 8 e 9): escrevam o titulo principal, o gancho inicial de 30 segundos, a divisao completa dos 4 capitulos (para video longo 15-17 min) e os 2 capitulos (para video medio 8-10 min) com a ficha de elenco (cast_list).", expected_output="Roteiro modular completo estruturado por capitulos.", agent=ag7_a_9_roteiro)
time.sleep(6)
tarefa_idiomas_midia = Task(description="Celulas C e D (Agentes 10 a 15): entreguem os titulos e ganchos adaptados culturalmente para Espanhol (ES) e Ingles (EN), os 3 cortes virais selecionados (16:9 e 9:16) e os descritores visuais para Pixabay e FLUX.", expected_output="Entregavel completo de transcriacao cultural ES/EN, cortes virais e direcao de arte.", agent=ag10_a_12_idiomas)
time.sleep(6)
tarefa_dist_bi = Task(description="Celulas E e F (Agentes 16 a 21): entreguem o resumo Answer-First do artigo de blog, a grade horaria exata respeitando a trava de 8h entre video medio e longo, a confirmacao do selo de conteudo sintetico/IA e os KPIs de monitoramento.", expected_output="Plano final de publicacao SEO/GEO, grade horaria blindada e metricas de BI.", agent=ag16_a_18_dist)
equipe = Crew(agents=[ag1_ceo_op, ag2_cpo, ag3_coo, ag4_auditor_a, ag5_minerador, ag6_seo_geo, ag7_a_9_roteiro, ag10_a_12_idiomas, ag13_a_15_midia, ag16_a_18_dist, ag19_a_21_bi], tasks=[tarefa_conselho, tarefa_inteligencia, tarefa_roteiro, tarefa_idiomas_midia, tarefa_dist_bi], process=Process.sequential, verbose=True)
resultado_geral = equipe.kickoff()
linhas_entregas = [
{"Departamento": "1. Conselho de Diretoria (Agentes 1-3)", "Conteudo Real Produzido": str(tarefa_conselho.output)},
{"Departamento": "2. Celula A - Inteligencia & SEO/GEO (Agentes 4-6)", "Conteudo Real Produzido": str(tarefa_inteligencia.output)},
{"Departamento": "3. Celula B - Roteiro Modular & Elenco (Agentes 7-9)", "Conteudo Real Produzido": str(tarefa_roteiro.output)},
{"Departamento": "4. Celulas C e D - Idiomas ES/EN & Cortes (Agentes 10-15)", "Conteudo Real Produzido": str(tarefa_idiomas_midia.output)},
{"Departamento": "5. Celulas E e F - Publicacao, Trava 8h & BI (Agentes 16-21)", "Conteudo Real Produzido": str(tarefa_dist_bi.output)}
]
df_entregas = pd.DataFrame(linhas_entregas)
df_fontes = pd.DataFrame(fontes_reais)
writer = pd.ExcelWriter("relatorios/Relatorio_Executivo_21_Agentes.xlsx", engine="openpyxl")
df_entregas.to_excel(writer, sheet_name="Producao_21_Agentes", index=False)
df_fontes.to_excel(writer, sheet_name="Fontes_Reais_Pesquisadas", index=False)
writer.close()
css_estilo = "body{font-family:Arial,sans-serif;background:#f8fafc;color:#0f172a;padding:24px;} h1,h2{color:#1e3a8a;} .cabecalho{background:#e2e8f0;padding:12px;border-radius:6px;margin-bottom:20px;} table{width:100%;border-collapse:collapse;background:#fff;margin-bottom:28px;} th{background:#1e293b;color:#fff;padding:12px;text-align:left;} td{padding:12px;border:1px solid #cbd5e1;vertical-align:top;white-space:pre-wrap;line-height:1.5;}"
html_entregas = df_entregas.to_html(index=False, border=0)
html_fontes = df_fontes.to_html(index=False, border=0)
html_completo = f"Relatorio Completo - 21 Agentes{css_estilo}Relatorio Executivo Completo - Fabrica Autonoma (21 Agentes)Data/Hora: {DATA_ATUAL} | Prioridade: {PRIORIDADE} | Marcha: {NIVEL_MARCHA} | Nicho: {NICHO_CEO}1. Entregas Reais de Cada Celula (Agentes 1 a 21){html_entregas}2. Fontes Independentes Reais Coletadas na Internet (Zero TV/Portais){html_fontes}"
open("relatorios/Relatorio_Executivo_21_Agentes.html", "w", encoding="utf-8").write(html_completo)
open("saidas_json/pacote_ciclo_atual.json", "w", encoding="utf-8").write(json.dumps({"data": DATA_ATUAL, "fontes": fontes_reais, "entregas": linhas_entregas}, ensure_ascii=False, indent=2))
print("Relatorios completos e reais gerados com sucesso!")
