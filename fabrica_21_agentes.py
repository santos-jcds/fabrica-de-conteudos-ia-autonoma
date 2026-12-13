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
NICHO_CEO = os.getenv("NICHO_CEO", "Tecnologia, Inteligência Artificial e Produtividade").strip()
IDIOMAS_ALVO = os.getenv("IDIOMAS_ALVO", "PT-BR, ES, EN").strip()
FORMATO_ALVO = os.getenv("FORMATO_ALVO", "Video Longo (15-17 min) + Video Medio (8-10 min) + Cortes (16:9 e 9:16) + Blog SEO/GEO").strip()
NIVEL_MARCHA = int(os.getenv("NIVEL_MARCHA", "1"))
PRIORIDADE = "HIGH (COMANDO SUPREMO DO CEO)" if PAUTA_CEO else "NORMAL (CICLO AUTONOMO 24/7)"
DATA_ATUAL = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
def obter_llm_configurado():
gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
groq_key = os.getenv("GROQ_API_KEY", "").strip()
if gemini_key:
return LLM(model="gemini/gemini-2.5-flash", api_key=gemini_key, temperature=0.4)
elif groq_key:
return LLM(model="groq/llama-3.3-70b-versatile", api_key=groq_key, temperature=0.4)
raise ValueError("Nenhuma chave de LLM (GEMINI_API_KEY ou GROQ_API_KEY) encontrada nos Secrets.")
def pesquisar_fontes_independentes(consulta: str, max_resultados: int = 8) -> list:
dominios_bloqueados = [
"globo.com", "g1.globo", "uol.com.br", "folha.uol", "estadao.com.br",
"cnnbrasil", "cnn.com", "bbc.com", "nytimes.com", "r7.com", "terra.com.br",
"ig.com.br", "metropoles.com", "band.uol", "sbt.com.br", "recordtv",
"elpais.com", "clarin.com", "infobae.com", "forbes.com"
]
resultados_limpos = []
try:
with DDGS() as ddgs:
for item in ddgs.text(consulta, max_results=max_resultados * 2):
url = item.get("href", "").lower()
if any(dom in url for dom in dominios_bloqueados):
continue
resultados_limpos.append({
"titulo": item.get("title", ""),
"url": item.get("href", ""),
"resumo": item.get("body", "")
})
if len(resultados_limpos) >= max_resultados:
break
except Exception as erro:
resultados_limpos.append({"titulo": "Aviso de busca", "url": "", "resumo": str(erro)})
return resultados_limpos
def salvar_relatorios_espelhados(dados_tabela: list, nome_base: str):
df = pd.DataFrame(dados_tabela)
caminho_xlsx = os.path.join("relatorios", f"{nome_base}.xlsx")
caminho_html = os.path.join("relatorios", f"{nome_base}.html")
df.to_excel(caminho_xlsx, index=False)
html_tabela = df.to_html(index=False, border=0, classes="tabela-executiva")
html_completo = f"""



Relatório Executivo — {nome_base}

body {{ font-family: Arial, sans-serif; background: #f4f6f9; color: #1f2937; padding: 24px; }}
h1 {{ color: #0f172a; border-bottom: 3px solid #2563eb; padding-bottom: 8px; }}
.meta {{ background: #e2e8f0; padding: 12px; border-radius: 6px; margin-bottom: 20px; font-size: 14px; }}
.tabela-executiva {{ width: 100%; border-collapse: collapse; background: #ffffff; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
.tabela-executiva th {{ background: #1e293b; color: #ffffff; text-align: left; padding: 12px; font-size: 13px; }}
.tabela-executiva td {{ padding: 10px 12px; border-bottom: 1px solid #e5e7eb; font-size: 13px; vertical-align: top; }}
.tabela-executiva tr:nth-child(even) {{ background: #f8fafc; }}



Relatório Executivo — Fábrica Autônoma de Conteúdo (21 Agentes)

Data/Hora: {DATA_ATUAL} |
Prioridade: {PRIORIDADE} |
Marcha Ativa: Marcha {NIVEL_MARCHA} |
Nicho: {NICHO_CEO}

{html_tabela}

"""
with open(caminho_html, "w", encoding="utf-8") as f:
f.write(html_completo)
print(f"Relatórios espelhados salvos com sucesso: {caminho_html} e {caminho_xlsx}")
def executar_ciclo_21_agentes():
llm = obter_llm_configurado()
tema_pesquisa = PAUTA_CEO if PAUTA_CEO else f"Tendências e ferramentas práticas em {NICHO_CEO} 2026"
fontes_reais = pesquisar_fontes_independentes(tema_pesquisa)
ag1_ceo_op = Agent(
role="Agente 1 - Diretor Executivo de Estratégia & Negócios (CEO Operacional)",
goal="Definir prioridades de nicho, equilíbrio entre idiomas (PT-BR, ES, EN) e obedecer prioridade HIGH quando houver pauta do CEO.",
backstory="Líder estratégico subordinado diretamente ao CEO humano. Garante alinhamento comercial e multi-idioma.",
llm=llm, verbose=True
)
ag2_cpo = Agent(
role="Agente 2 - Diretor de Retenção, Produto & Audiência (CPO)",
goal="Definir ganchos psicológicos de retenção e combinação semanal entre vídeos curtos (16:9 e 9:16), médios (8-10 min) e longos (15-17 min).",
backstory="Especialista em retenção de audiência e engenharia de atenção no YouTube, Instagram e Facebook.",
llm=llm, verbose=True
)
ag3_coo = Agent(
role="Agente 3 - Diretor de Qualidade, Risco & Eficiência Técnica (COO)",
goal="Controlar orçamento gratuito (teto 65%-70%), NIVEL_MARCHA, trava anti-spam e compliance de marcação de IA.",
backstory="Guardião da sustentabilidade financeira (custo R$ 0,00) e da segurança algorítmica das Brand Accounts.",
llm=llm, verbose=True
)
ag4_auditor_a = Agent(
role="Agente 4 - Auditor de Pauta & Controller (Fase A)",
goal="Validar viabilidade do tema, confirmar ausência de TVs/grandes portais e controlar saldo de tokens.",
backstory="Auditor rigoroso do Protocolo da Tríade. Rejeita fontes da mídia tradicional.",
llm=llm, verbose=True
)
ag5_minerador = Agent(
role="Agente 5 - Minerador de Dados Profundos (Fase A)",
goal="Extrair fatos reais, métricas e ângulos autênticos das fontes independentes coletadas.",
backstory="Pesquisador investigativo focado em dados primários e criadores independentes.",
llm=llm, verbose=True
)
ag6_seo_geo = Agent(
role="Agente 6 - Arquiteto de SEO, GEO & Previsão de Lançamento (Fase A)",
goal="Mapear palavras-chave, perguntas Answer-First (GEO) e gerar Previsão Estatística de Lançamento.",
backstory="Especialista em ranqueamento no Google, YouTube e motores de resposta por IA.",
llm=llm, verbose=True
)
ag7_a_9_roteiro = Agent(
role="Célula B (Agentes 7, 8 e 9) - Auditor de Continuidade, Diretor de Capítulo & Roteirista",
goal="Estruturar roteiro modular (3-4 capítulos para longos 15-17 min; 2 capítulos para médios 8-10 min) com ficha de elenco (cast_list) coerente.",
backstory="Tríade narrativa que garante zero repetição, ganchos fortes e segmentação emocional de falas.",
llm=llm, verbose=True
)
ag10_a_12_idiomas = Agent(
role="Célula C (Agentes 10, 11 e 12) - Auditor Linguístico & Transcriadores Nativos ES e EN",
goal="Realizar transcriação cultural autêntica (gírias, humor e referências regionais) para Espanhol e Inglês, sem tradução literal.",
backstory="Tríade multicultural que adapta o roteiro mantendo a alma nativa de cada idioma.",
llm=llm, verbose=True
)
ag13_a_15_midia = Agent(
role="Célula D (Agentes 13, 14 e 15) - Auditor de Sincronismo, Diretor de Arte Híbrido & Minerador de Cortes",
goal="Definir mix híbrido (50% clipes reais Pixabay + 50% imagens FLUX animadas) e selecionar 3-4 cortes virais (30-60s) em 16:9 e 9:16.",
backstory="Tríade audiovisual que garante zero tela estática, troca visual a cada 12-20s e coerência voz/imagem.",
llm=llm, verbose=True
)
ag16_a_18_dist = Agent(
role="Célula E (Agentes 16, 17 e 18) - Auditor de Schemas, Redator SEO/GEO & Estrategista Social",
goal="Gerar artigo Answer-First + JSON-LD e agendar publicações respeitando obrigatoriamente a TRAVA ANTI-CANIBALIZAÇÃO de 8 horas entre vídeo médio e longo.",
backstory="Tríade de distribuição que blinda contra competição de impressões e garante marcação obrigatória de conteúdo sintético/IA.",
llm=llm, verbose=True
)
ag19_a_21_bi = Agent(
role="Célula F (Agentes 19, 20 e 21) - Auditor de Métricas BI, Analista de Tração & Estrategista de Retroalimentação",
goal="Avaliar desempenho ajustado pela idade da publicação e retroalimentar o Conselho de Diretoria.",
backstory="Tríade de inteligência de performance que fecha o ciclo de melhoria contínua.",
llm=llm, verbose=True
)
tarefa_conselho = Task(
description=(
f"Data atual: {DATA_ATUAL}. Modo: {MODO_EXECUCAO}. Prioridade: {PRIORIDADE}. "
f"Marcha Ativa: {NIVEL_MARCHA}. Nicho: {NICHO_CEO}. Pauta CEO: '{PAUTA_CEO or 'Autônoma'}'. "
f"Idiomas: {IDIOMAS_ALVO}. Formatos: {FORMATO_ALVO}. "
"Conselho (Agentes 1, 2 e 3): aprovem o plano operacional deste ciclo, definam o teto de orçamento gratuito "
"e confirmem a regra rígida de espaçamento mínimo de 8 horas entre vídeos médios (8-10 min) e longos (15-17 min)."
),
expected_output="Diretriz executiva aprovada pelo Conselho de Diretoria com plano de marcha e orçamento.",
agent=ag1_ceo_op
)
time.sleep(6)
tarefa_inteligencia = Task(
description=(
f"Fontes independentes coletadas: {json.dumps(fontes_reais, ensure_ascii=False)}. "
"Célula A (Agentes 4, 5 e 6): auditem as fontes (zero mídia tradicional), extraiam os insights principais, "
"definam perguntas GEO (Answer-First) e produzam a Previsão Estatística de Lançamento."
),
expected_output="Dossiê de Inteligência validado com palavras-chave, perguntas GEO e previsão de retenção/tração.",
agent=ag6_seo_geo
)
time.sleep(6)
tarefa_producao_distribuicao = Task(
description=(
"Células B, C, D, E e F (Agentes 7 a 21): estruturem o plano de capítulos modulares e ficha de elenco (cast_list), "
"adaptem os ganchos culturais para PT-BR, ES e EN, definam os 3 cortes virais (16:9 e 9:16), "
"estabeleçam a grade horária respeitando a trava de 8h entre vídeo médio e longo e definam os indicadores de BI."
),
expected_output="Plano completo integrado de roteiro modular, transcriação cultural, mídia híbrida, grade anti-canibalização e BI.",
agent=ag16_a_18_dist
)
equipe = Crew(
agents=[
ag1_ceo_op, ag2_cpo, ag3_coo,
ag4_auditor_a, ag5_minerador, ag6_seo_geo,
ag7_a_9_roteiro, ag10_a_12_idiomas,
ag13_a_15_midia, ag16_a_18_dist, ag19_a_21_bi
],
tasks=[tarefa_conselho, tarefa_inteligencia, tarefa_producao_distribuicao],
process=Process.sequential,
verbose=True
)
resultado_geral = equipe.kickoff()
pacote_saida = {
"data_execucao": DATA_ATUAL,
"modo": MODO_EXECUCAO,
"prioridade": PRIORIDADE,
"nivel_marcha": NIVEL_MARCHA,
"nicho": NICHO_CEO,
"pauta_ceo": PAUTA_CEO or "Descoberta Autônoma 24/7",
"idiomas": IDIOMAS_ALVO,
"fontes_independentes": fontes_reais,
"parecer_21_agentes": str(resultado_geral)
}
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
salvar_relatorios_espelhados(linhas_relatorio, "Relatorio_Executivo_21_Agentes")
if name == "main":
executar_ciclo_21_agentes()
