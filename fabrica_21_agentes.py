import os, json, time, re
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
NIVEL_MARCHA = int(os.getenv("NIVEL_MARCHA", "1"))
PRIORIDADE = "HIGH (COMANDO SUPREMO DO CEO)" if PAUTA_CEO else "NORMAL (CICLO AUTONOMO 24/7)"
DATA_ATUAL = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
groq_key = os.getenv("GROQ_API_KEY", "").strip()
llm = LLM(model="gemini/gemini-3.5-flash-lite", api_key=gemini_key, temperature=0.3) if gemini_key else LLM(model="groq/llama-3.3-70b-versatile", api_key=groq_key, temperature=0.3)
dominios_bloqueados = ("globo.com", "g1.globo", "uol.com.br", "folha.uol", "estadao.com.br", "cnnbrasil", "cnn.com", "bbc.com", "nytimes.com", "r7.com", "terra.com.br", "ig.com.br", "metropoles.com", "band.uol", "sbt.com.br", "recordtv", "elpais.com", "clarin.com", "infobae.com", "forbes.com", "espn", "fightingillini")
palavras_obrigatorias = ("ia", "inteligencia artificial", "artificial intelligence", "ai", "automacao", "agentes", "produtividade", "tecnologia", "software", "ferramentas")
tema_pesquisa = PAUTA_CEO if PAUTA_CEO else "ferramentas inteligencia artificial automacao produtividade 2026"
brutos = DDGS().text(tema_pesquisa, region="br-pt", max_results=25)
fontes_reais = [{"Fonte": x.get("title", ""), "Link": x.get("href", ""), "Resumo Coletado": x.get("body", "")} for x in brutos if not any(d in x.get("href", "").lower() for d in dominios_bloqueados) and any(p in (x.get("title", "") + " " + x.get("body", "")).lower() for p in palavras_obrigatorias)][:8]
regra_stack = "REGRA ESTRITA: Nossa fabrica opera com custo R$ 0,00 usando APENAS Gemini 3.5 Flash Lite, Groq, Cloudflare Workers AI (FLUX), Pixabay, Edge-TTS, FFmpeg e Cloudflare Pages. NUNCA mencione GPT-4o, Claude ou creditos pagos."
ag1_ceo_op = Agent(role="Agente 1 - Diretor Executivo de Estrategia (CEO Operacional)", goal=f"Definir tema concreto, idiomas ({IDIOMAS_ALVO}) e prioridade ({PRIORIDADE}). {regra_stack}", backstory="Diretor subordinado ao CEO humano.", llm=llm, verbose=True)
ag2_cpo = Agent(role="Agente 2 - Diretor de Retencao e Produto (CPO)", goal=f"Definir ganchos de retencao para videos curtos (30-60s), medios (8-10 min) e longos (15-17 min). {regra_stack}", backstory="Especialista em retencao de audiencia.", llm=llm, verbose=True)
ag3_coo = Agent(role="Agente 3 - Diretor de Qualidade e Risco (COO)", goal=f"Controlar Marcha {NIVEL_MARCHA}, cota gratuita (teto 65%-70%), selo de IA e trava de 8h entre video medio e longo. {regra_stack}", backstory="Guardiao da seguranca e custo zero.", llm=llm, verbose=True)
ag6_seo_geo = Agent(role="Celula A (Agentes 4, 5 e 6) - Inteligencia, SEO/GEO e Previsao", goal=f"Extrair fatos reais das fontes fornecidas, definir palavras-chave, perguntas Answer-First (GEO) e Previsao Estatistica de Lancamento. {regra_stack}", backstory="Analistas de dados independentes.", llm=llm, verbose=True)
ag7_a_9_roteiro = Agent(role="Celula B (Agentes 7, 8 e 9) - Roteiro Modular e Elenco", goal=f"Criar titulo de alto CTR, gancho de 30s, 4 capitulos (video longo 15-17 min), 2 capitulos (video medio 8-10 min) e ficha de elenco (cast_list). {regra_stack}", backstory="Roteiristas especialistas em retencao.", llm=llm, verbose=True)
ag10_a_12_idiomas = Agent(role="Celula C (Agentes 10, 11 e 12) - Transcriacao Cultural ES e EN", goal=f"Adaptar culturalmente titulos e ganchos para Espanhol e Ingles ({IDIOMAS_ALVO}), sem traducao literal. {regra_stack}", backstory="Especialistas nativos em adaptacao cultural.", llm=llm, verbose=True)
ag13_a_15_midia = Agent(role="Celula D (Agentes 13, 14 e 15) - Arte Hibrida e Cortes Virais", goal=f"Definir descritores visuais (50% Pixabay + 50% FLUX) e 3 cortes virais (30-60s) em 16:9 e 9:16. {regra_stack}", backstory="Diretores de arte e editores.", llm=llm, verbose=True)
ag16_a_18_dist = Agent(role="Celula E (Agentes 16, 17 e 18) - SEO/GEO e Grade Social", goal=f"Escrever introducao Answer-First do artigo, grade horaria com trava minima de 8 horas entre video medio e longo e KPIs de BI (Agentes 19-21). {regra_stack}", backstory="Estrategistas de publicacao e BI.", llm=llm, verbose=True)
t1 = Task(description=f"Data: {DATA_ATUAL}. Marcha: {NIVEL_MARCHA}. Nicho: {NICHO_CEO}. Pauta CEO: '{PAUTA_CEO or 'Autonoma'}'. Escrevam em topicos claros e objetivos (sem caracteres estranhos) a decisao do Conselho (Agentes 1-3): tema escolhido, metas de retencao, confirmacao do custo R$ 0,00 e da trava de 8 horas entre video medio e longo.", expected_output="Diretriz executiva limpa e objetiva do Conselho.", agent=ag1_ceo_op)
time.sleep(6)
t2 = Task(description=f"Baseado EXCLUSIVAMENTE nestas fontes reais coletadas hoje: {json.dumps(fontes_reais, ensure_ascii=False)}. Celula A (Agentes 4-6): listem os fatos reais encontrados, 5 palavras-chave, 3 perguntas GEO (Answer-First) e a Previsao Estatistica de Lancamento (CTR, retencao e tracao).", expected_output="Dossie real de inteligencia e previsao.", agent=ag6_seo_geo)
time.sleep(6)
t3 = Task(description="Celula B (Agentes 7-9): criem o titulo principal, o gancho inicial de 30s, os 4 capitulos do video longo (15-17 min), os 2 capitulos do video medio (8-10 min) e o elenco (cast_list).", expected_output="Estrutura modular completa dos roteiros.", agent=ag7_a_9_roteiro)
time.sleep(6)
t4 = Task(description="Celulas C e D (Agentes 10-15): entreguem os titulos e ganchos adaptados culturalmente para Espanhol (ES) e Ingles (EN), os 3 cortes virais (16:9 e 9:16) e os prompts visuais para Pixabay e FLUX.", expected_output="Adaptacoes ES/EN, cortes virais e direcao visual.", agent=ag10_a_12_idiomas)
time.sleep(6)
t5 = Task(description="Celulas E e F (Agentes 16-21): entreguem o bloco Answer-First do artigo de blog, a grade horaria respeitando a trava de 8h entre video medio e longo, o aviso de selo de IA e os KPIs de monitoramento.", expected_output="Plano de blog SEO/GEO, grade horaria e BI.", agent=ag16_a_18_dist)
equipe = Crew(agents=[ag1_ceo_op, ag2_cpo, ag3_coo, ag6_seo_geo, ag7_a_9_roteiro, ag10_a_12_idiomas, ag13_a_15_midia, ag16_a_18_dist], tasks=[t1, t2, t3, t4, t5], process=Process.sequential, verbose=True)
equipe.kickoff()
def limpar_texto_excel(txt):
return re.sub(r'[#*`]', '', str(txt)).replace('\n', '\n').strip()
def formatar_texto_html(txt):
t = str(txt).replace('\n', '\n').replace('&', '&').replace('<', '<').replace('>', '>')
t = re.sub(r'**(.+?)**', r'\1', t)
t = re.sub(r'^###\s*(.+)$', r'\1', t, flags=re.M)
t = re.sub(r'^##\s*(.+)$', r'\1', t, flags=re.M)
t = re.sub(r'^#\s*(.+)$', r'\1', t, flags=re.M)
return t.replace('\n', '
')
linhas_excel = [
{"Departamento": "1. Conselho de Diretoria (Agentes 1-3)", "Entrega Real": limpar_texto_excel(t1.output)},
{"Departamento": "2. Celula A - Inteligencia & SEO/GEO (Agentes 4-6)", "Entrega Real": limpar_texto_excel(t2.output)},
{"Departamento": "3. Celula B - Roteiro Modular & Elenco (Agentes 7-9)", "Entrega Real": limpar_texto_excel(t3.output)},
{"Departamento": "4. Celulas C e D - Idiomas ES/EN & Cortes (Agentes 10-15)", "Entrega Real": limpar_texto_excel(t4.output)},
{"Departamento": "5. Celulas E e F - Publicacao, Trava 8h & BI (Agentes 16-21)", "Entrega Real": limpar_texto_excel(t5.output)}
]
df_entregas = pd.DataFrame(linhas_excel)
df_fontes = pd.DataFrame(fontes_reais)
writer = pd.ExcelWriter("relatorios/Relatorio_Executivo_21_Agentes.xlsx", engine="openpyxl")
df_entregas.to_excel(writer, sheet_name="Producao_21_Agentes", index=False)
df_fontes.to_excel(writer, sheet_name="Fontes_Reais_Pesquisadas", index=False)
writer.close()
lt, gt = chr(60), chr(62)
linhas_html_entregas = "".join([f"{lt}tr{gt}{lt}td class='dep'{gt}{x['Departamento']}{lt}/td{gt}{lt}td{gt}{formatar_texto_html(x['Entrega Real'])}{lt}/td{gt}{lt}/tr{gt}" for x in linhas_excel])
linhas_html_fontes = "".join([f"{lt}tr{gt}{lt}td{gt}{lt}strong{gt}{x['Fonte']}{lt}/strong{gt}{lt}br{gt}{lt}a href='{x['Link']}' target='_blank'{gt}{x['Link']}{lt}/a{gt}{lt}/td{gt}{lt}td{gt}{x['Resumo Coletado']}{lt}/td{gt}{lt}/tr{gt}" for x in fontes_reais])
pagina_html = f"{lt}!DOCTYPE html{gt}{lt}html lang='pt-BR'{gt}{lt}head{gt}{lt}meta charset='UTF-8'{gt}{lt}title{gt}Relatorio Executivo - 21 Agentes{lt}/title{gt}{lt}style{gt}body{{font-family:'Segoe UI',Arial,sans-serif;background:#f1f5f9;color:#1e293b;padding:30px;line-height:1.6;}} .box{{max-width:1200px;margin:auto;background:#fff;padding:30px;border-radius:10px;box-shadow:0 4px 12px rgba(0,0,0,0.08);}} h1{{color:#0f172a;border-bottom:3px solid #2563eb;padding-bottom:10px;}} h2{{color:#1e40af;margin-top:30px;}} h3{{color:#0f172a;margin:12px 0 4px 0;font-size:16px;}} .meta{{background:#eff6ff;border-left:4px solid #2563eb;padding:12px 16px;margin-bottom:24px;border-radius:4px;}} table{{width:100%;border-collapse:collapse;margin-top:12px;}} th{{background:#1e293b;color:#fff;padding:14px;text-align:left;font-size:14px;}} td{{padding:14px;border:1px solid #cbd5e1;vertical-align:top;font-size:14px;}} tr:nth-child(even){{background:#f8fafc;}} .dep{{width:24%;font-weight:bold;color:#1e3a8a;background:#f1f5f9;}}{lt}/style{gt}{lt}/head{gt}{lt}body{gt}{lt}div class='box'{gt}{lt}h1{gt}Relatorio Executivo - Fabrica Autonoma de Conteudo (21 Agentes){lt}/h1{gt}{lt}div class='meta'{gt}{lt}strong{gt}Data/Hora:{lt}/strong{gt} {DATA_ATUAL} | {lt}strong{gt}Prioridade:{lt}/strong{gt} {PRIORIDADE} | {lt}strong{gt}Marcha:{lt}/strong{gt} Marcha {NIVEL_MARCHA} | {lt}strong{gt}Nicho:{lt}/strong{gt} {NICHO_CEO}{lt}/div{gt}{lt}h2{gt}1. Entregas Reais por Departamento (Conselho e 6 Celulas){lt}/h2{gt}{lt}table{gt}{lt}tr{gt}{lt}th{gt}Departamento{lt}/th{gt}{lt}th{gt}Entrega Real Produzida{lt}/th{gt}{lt}/tr{gt}{linhas_html_entregas}{lt}/table{gt}{lt}h2{gt}2. Fontes Independentes Reais Coletadas na Internet (Zero TV/Portais){lt}/h2{gt}{lt}table{gt}{lt}tr{gt}{lt}th{gt}Fonte e Link Original{lt}/th{gt}{lt}th{gt}Resumo Extraido{lt}/th{gt}{lt}/tr{gt}{linhas_html_fontes}{lt}/table{gt}{lt}/div{gt}{lt}/body{gt}{lt}/html{gt}"
open("relatorios/Relatorio_Executivo_21_Agentes.html", "w", encoding="utf-8").write(pagina_html)
print("Relatorios limpos e reais gerados com sucesso!")
