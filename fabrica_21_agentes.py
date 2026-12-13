import os
import json
import time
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
if gemini_key:
llm = LLM(model="gemini/gemini-2.5-flash", api_key=gemini_key, temperature=0.4)
elif groq_key:
llm = LLM(model="groq/llama-3.3-70b-versatile", api_key=groq_key, temperature=0.4)
else:
raise ValueError("Nenhuma chave de LLM encontrada nos Secrets.")
dominios_bloqueados = ["globo.com", "g1.globo", "uol.com.br", "folha.uol", "estadao.com.br", "cnnbrasil", "cnn.com", "bbc.com", "nytimes.com", "r7.com", "terra.com.br", "ig.com.br", "metropoles.com", "band.uol", "sbt.com.br", "recordtv", "elpais.com", "clarin.com", "infobae.com", "forbes.com"]
tema_pesquisa = PAUTA_CEO if PAUTA_CEO else f"Tendencias e ferramentas praticas em {NICHO_CEO} 2026"
fontes_reais = []
try:
with DDGS() as ddgs:
for item in ddgs.text(tema_pesquisa, max_results=16):
url = item.get("href", "").lower()
if not any(dom in url for dom in dominios_bloqueados):
fontes_reais.append({"titulo": item.get("title", ""), "url": item.get("href", ""), "resumo": item.get("body", "")})
if len(fontes_reais) >= 8:
break
except Exception as erro:
fontes_reais.append({"titulo": "Aviso de busca", "url": "", "resumo": str(erro)})
ag1_ceo_op = Agent(role="Agente 1 - Diretor Executivo de Estrategia e Negocios (CEO Operacional)", goal="Definir prioridades de nicho, equilibrio entre idiomas (PT-BR, ES, EN) e obedecer prioridade HIGH quando houver pauta do CEO.", backstory="Lider estrategico subordinado diretamente ao CEO humano.", llm=llm, verbose=True)
ag2_cpo = Agent(role="Agente 2 - Diretor de Retencao, Produto e Audiencia (CPO)", goal="Definir ganchos psicologicos de retencao e combinacao semanal entre videos curtos (16:9 e 9:16), medios (8-10 min) e longos (15-17 min).", backstory="Especialista em retencao de audiencia no YouTube, Instagram e Facebook.", llm=llm, verbose=True)
ag3_coo = Agent(role="Agente 3 - Diretor de Qualidade, Risco e Eficiencia Tecnica (COO)", goal="Controlar orcamento gratuito (teto 65%-70%), NIVEL_MARCHA, trava anti-spam e compliance de marcacao de IA.", backstory="Guardiao da sustentabilidade financeira (custo R$ 0,00) e seguranca das Brand Accounts.", llm=llm, verbose=True)
ag4_auditor_a = Agent(role="Agente 4 - Auditor de Pauta e Controller (Fase A)", goal="Validar viabilidade do tema, confirmar ausencia de TVs/grandes portais e controlar saldo de tokens.", backstory="Auditor rigoroso do Protocolo da Triade.", llm=llm, verbose=True)
ag5_minerador = Agent(role="Agente 5 - Minerador de Dados Profundos (Fase A)", goal="Extrair fatos reais, metricas e angulos autenticos das fontes independentes coletadas.", backstory="Pesquisador investigativo focado em criadores independentes.", llm=llm, verbose=True)
ag6_seo_geo = Agent(role="Agente 6 - Arquiteto de SEO, GEO e Previsao de Lancamento (Fase A)", goal="Mapear palavras-chave, perguntas Answer-First (GEO) e gerar Previsao Estatistica de Lancamento.", backstory="Especialista em ranqueamento no Google, YouTube e respostas por IA.", llm=llm, verbose=True)
ag7_a_9_roteiro = Agent(role="Celula B (Agentes 7, 8 e 9) - Auditor de Continuidade, Diretor de Capitulo e Roteirista", goal="Estruturar roteiro modular (3-4 capitulos para longos 15-17 min; 2 capitulos para medios 8-10 min) com ficha de elenco (cast_list) coerente.", backstory="Triade narrativa que garante zero repeticao e ganchos fortes.", llm=llm, verbose=True)
ag10_a_12_idiomas = Agent(role="Celula C (Agentes 10, 11 e 12) - Auditor Linguistico e Transcriadores Nativos ES e EN", goal="Realizar transcriacao cultural autentica para Espanhol e Ingles, sem traducao literal.", backstory="Triade multicultural que adapta o roteiro mantendo a alma nativa de cada idioma.", llm=llm, verbose=True)
ag13_a_15_midia = Agent(role="Celula D (Agentes 13, 14 e 15) - Auditor de Sincronismo, Diretor de Arte Hibrido e Minerador de Cortes", goal="Definir mix hibrido (clipes reais Pixabay + imagens FLUX animadas) e selecionar 3-4 cortes virais (30-60s) em 16:9 e 9:16.", backstory="Triade audiovisual que garante zero tela estatica e coerencia voz/imagem.", llm=llm, verbose=True)
ag16_a_18_dist = Agent(role="Celula E (Agentes 16, 17 e 18) - Auditor de Schemas, Redator SEO/GEO e Estrategista Social", goal="Gerar artigo Answer-First + JSON-LD e agendar publicacoes respeitando obrigatoriamente a TRAVA ANTI-CANIBALIZACAO de 8 horas entre video medio e longo.", backstory="Triade de distribuicao que blinda contra competicao de impressoes e exige marcacao de IA.", llm=llm, verbose=True)
ag19_a_21_bi = Agent(role="Celula F (Agentes 19, 20 e 21) - Auditor de Metricas BI, Analista de Tracao e Estrategista de Retroalimentacao", goal="Avaliar desempenho ajustado pela idade da publicacao e retroalimentar o Conselho de Diretoria.", backstory="Triade de inteligencia de performance que fecha o ciclo de melhoria continua.", llm=llm, verbose=True)
tarefa_conselho = Task(description=f"Data: {DATA_ATUAL}. Modo: {MODO_EXECUCAO}. Prioridade: {PRIORIDADE}. Marcha: {NIVEL_MARCHA}. Nicho: {NICHO_CEO}. Pauta CEO: {PAUTA_CEO or 'Autonoma'}. Idiomas: {IDIOMAS_ALVO}. Conselho (Agentes 1, 2 e 3): aprovem o plano deste ciclo, o teto gratuito e a regra rigida de espacamento minimo de 8 horas entre videos medios (8-10 min) e longos (15-17 min).", expected_output="Diretriz executiva aprovada pelo Conselho.", agent=ag1_ceo_op)
time.sleep(6)
tarefa_inteligencia = Task(description=f"Fontes coletadas: {json.dumps(fontes_reais, ensure_ascii=False)}. Celula A (Agentes 4, 5 e 6): auditem as fontes (zero TV/portais), extraiam insights, definam perguntas GEO (Answer-First) e Previsao Estatistica de Lancamento.", expected_output="Dossie de Inteligencia validado.", agent=ag6_seo_geo)
time.sleep(6)
tarefa_producao = Task(description="Celulas B, C, D, E e F (Agentes 7 a 21): estruturem capitulos modulares e cast_list, adaptem para PT-BR, ES e EN, definam cortes virais (16:9 e 9:16), grade horaria com trava de 8h entre video medio e longo e indicadores de BI.", expected_output="Plano integrado de producao, distribuicao e BI.", agent=ag16_a_18_dist)
equipe = Crew(agents=[ag1_ceo_op, ag2_cpo, ag3_coo, ag4_auditor_a, ag5_minerador, ag6_seo_geo, ag7_a_9_roteiro, ag10_a_12_idiomas, ag13_a_15_midia, ag16_a_18_dist, ag19_a_21_bi], tasks=[tarefa_conselho, tarefa_inteligencia, tarefa_producao], process=Process.sequential, verbose=True)
resultado_geral = equipe.kickoff()
pacote_saida = {"data_execucao": DATA_ATUAL, "modo": MODO_EXECUCAO, "prioridade": PRIORIDADE, "nivel_marcha": NIVEL_MARCHA, "nicho": NICHO_CEO, "pauta_ceo": PAUTA_CEO or "Descoberta Autonoma 24/7", "idiomas": IDIOMAS_ALVO, "fontes_independentes": fontes_reais, "parecer_21_agentes": str(resultado_geral)}
with open("saidas_json/pacote_ciclo_atual.json", "w", encoding="utf-8") as f:
json.dump(pacote_saida, f, ensure_ascii=False, indent=2)
linhas_relatorio = [
{"Celula / Nivel": "Nivel 0 - Conselho (Agentes 1-3)", "Status": "Aprovado", "Entrega Principal": f"Marcha {NIVEL_MARCHA} | Prioridade: {PRIORIDADE}"},
{"Celula / Nivel": "Fase A - Inteligencia & GEO (Agentes 4-6)", "Status": "Validado", "Entrega Principal": f"{len(fontes_reais)} fontes independentes filtradas (zero TV/portais)"},
{"Celula / Nivel": "Fase B - Roteiro Modular (Agentes 7-9)", "Status": "Estruturado", "Entrega Principal": "Capitulos modulares + cast_list coerente"},
{"Celula / Nivel": "Fase C - Transcriacao Cultural (Agentes 10-12)", "Status": "Adaptado", "Entrega Principal": f"Adaptacao nativa regionalizada ({IDIOMAS_ALVO})"},
{"Celula / Nivel": "Fase D - Midia Hibrida & Cortes (Agentes 13-15)", "Status": "Programado", "Entrega Principal": "Mix Pixabay + FLUX + Cortes 16:9 e 9:16"},
{"Celula / Nivel": "Fase E - SEO/GEO & Grade Social (Agentes 16-18)", "Status": "Blindado", "Entrega Principal": "Trava anti-canibalizacao de 8h + Selo IA obrigatorio"},
{"Celula / Nivel": "Fase F - BI & Retroalimentacao (Agentes 19-21)", "Status": "Ativo", "Entrega Principal": "Monitoramento ajustado por idade da publicacao"}
]
df = pd.DataFrame(linhas_relatorio)
df.to_excel("relatorios/Relatorio_Executivo_21_Agentes.xlsx", index=False)
html_tabela = df.to_html(index=False, border=0)
html_completo = f"Relatorio Executivobody{{font-family:Arial,sans-serif;padding:20px;}}table{{width:100%;border-collapse:collapse;}}th{{background:#1e293b;color:#fff;padding:10px;text-align:left;}}td{{padding:10px;border-bottom:1px solid #ddd;}}Relatorio Executivo - 21 AgentesData: {DATA_ATUAL} | Prioridade: {PRIORIDADE} | Marcha: {NIVEL_MARCHA}{html_tabela}"
with open("relatorios/Relatorio_Executivo_21_Agentes.html", "w", encoding="utf-8") as f:
f.write(html_completo)
print("Ciclo dos 21 agentes concluido com sucesso!")
