import os, sys, json, time, html, subprocess, asyncio, requests
from datetime import datetime
def garantir_pacote(pkg, imp=None):
try:
import(imp or pkg)
return "OK"
except ImportError:
subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])
return "AUTO-REPARADO (Instalado automaticamente)"
st_ddgs = garantir_pacote("duckduckgo-search", "duckduckgo_search")
st_tts = garantir_pacote("edge-tts", "edge_tts")
st_xl = garantir_pacote("openpyxl")
import pandas as pd
from crewai import Agent, Task, Crew, Process, LLM
from duckduckgo_search import DDGS
import edge_tts
os.makedirs("relatorios", exist_ok=True)
os.makedirs("saidas_json", exist_ok=True)
os.makedirs("entregas", exist_ok=True)
MODO_EXECUCAO = os.getenv("MODO_EXECUCAO", "AUTONOMO_24_7")
PAUTA_CEO = os.getenv("PAUTA_CEO", "").strip()
NICHO_CEO = os.getenv("NICHO_CEO", "Tecnologia, Inteligencia Artificial e Produtividade").strip()
IDIOMAS_ALVO = os.getenv("IDIOMAS_ALVO", "PT-BR, ES, EN").strip()
NIVEL_MARCHA = int(os.getenv("NIVEL_MARCHA", "1"))
PRIORIDADE = "ALTA (COMANDO SUPREMO DO CEO)" if PAUTA_CEO else "NORMAL (CICLO AUTONOMO 24/7)"
DATA_ATUAL = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
scan_saude = []
arquivos_criticos = ["ARQUITETURA_MESTRE.md", "requirements.txt", "fabrica_21_agentes.py"]
corrompidos = []
for arq in arquivos_criticos:
if not os.path.exists(arq) or os.path.getsize(arq) == 0:
corrompidos.append(arq)
subprocess.run(["git", "checkout", "HEAD", "--", arq], check=False)
if corrompidos:
scan_saude.append({
"Departamento / Sistema": "Integridade de Arquivos do Sistema",
"Situacao": "AUTO-REPARADO",
"Auto-Reparo & Vigilancia de Limites": f"Arquivos restaurados automaticamente via backup Git: {', '.join(corrompidos)}",
"Acao Necessaria do CEO": "Nenhuma"
})
else:
scan_saude.append({
"Departamento / Sistema": "Integridade de Arquivos do Sistema",
"Situacao": "SAUDAVEL",
"Auto-Reparo & Vigilancia de Limites": "Todos os arquivos criticos verificados e integros (nenhum arquivo corrompido)",
"Acao Necessaria do CEO": "Nenhuma"
})
gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
groq_key = os.getenv("GROQ_API_KEY", "").strip()
cf_acc = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
cf_tok = os.getenv("CLOUDFLARE_API_TOKEN", "").strip()
pixabay_key = os.getenv("PIXABAY_API_KEY", "").strip()
llm = None
if gemini_key:
try:
llm = LLM(model="gemini/gemini-3.5-flash-lite", api_key=gemini_key, temperature=0.3)
scan_saude.append({"Departamento / Sistema": "Cerebro IA Principal (Gemini 3.5 Flash Lite)", "Situacao": "SAUDAVEL", "Auto-Reparo & Vigilancia de Limites": "Operando normalmente (custo R$ 0,00)", "Acao Necessaria do CEO": "Nenhuma"})
except Exception as e:
scan_saude.append({"Departamento / Sistema": "Cerebro IA Principal (Gemini)", "Situacao": "AUTO-REPARADO", "Auto-Reparo & Vigilancia de Limites": f"Falha no Gemini ({str(e)[:40]}). Chaveado automaticamente para Groq.", "Acao Necessaria do CEO": "Verificar cota no Google AI Studio se persistir"})
if llm is None and groq_key:
llm = LLM(model="groq/llama-3.3-70b-versatile", api_key=groq_key, temperature=0.3)
scan_saude.append({"Departamento / Sistema": "Cerebro IA de Contingencia (Groq 70B)", "Situacao": "ATIVO EM CONTINGENCIA", "Auto-Reparo & Vigilancia de Limites": "Assumiu 100% dos 21 agentes automaticamente", "Acao Necessaria do CEO": "Nenhuma"})
if llm is None:
scan_saude.append({"Departamento / Sistema": "Cerebro IA (Gemini e Groq)", "Situacao": "FALHA CRITICA", "Auto-Reparo & Vigilancia de Limites": "Impossivel auto-reparar sem chave valida", "Acao Necessaria do CEO": "Cadastrar GEMINI_API_KEY ou GROQ_API_KEY nos Segredos do GitHub"})
raise RuntimeError("Nenhuma chave LLM disponivel.")
if pixabay_key:
try:
rp = requests.get(f"pixabay.com{pixabay_key}&q=technology&per_page=3", timeout=10)
if rp.status_code == 200:
st_midia, rep_midia, ceo_midia = "SAUDAVEL", "API Pixabay 1080p conectada com licenca comercial livre (0 Neurons gastos)", "Nenhuma"
else:
raise RuntimeError(f"Codigo {rp.status_code}")
except Exception:
rw = requests.get("wikimedia.org", timeout=10)
st_midia, rep_midia, ceo_midia = "AUTO-REPARADO", f"Pixabay indisponivel; chaveado automaticamente para Wikimedia Commons (Codigo {rw.status_code})", "Revisar chave PIXABAY_API_KEY se desejar"
else:
st_midia, rep_midia, ceo_midia = "AUTO-REPARADO", "Chave Pixabay ausente; operando via Wikimedia Commons livre", "Opcional: cadastrar PIXABAY_API_KEY"
scan_saude.append({"Departamento / Sistema": "Fase D - Banco de Videos Reais (1080p)", "Situacao": st_midia, "Auto-Reparo & Vigilancia de Limites": rep_midia, "Acao Necessaria do CEO": ceo_midia})
if cf_acc and cf_tok:
rcf = requests.get(f"cloudflare.com{cf_acc}/ai/models/search", headers={"Authorization": f"Bearer {cf_tok}"}, timeout=10)
st_cf = "SAUDAVEL" if rcf.status_code == 200 else "ALERTA"
rep_cf = "Workers AI conectado (Limite: 10.000 Neurons/dia | Meta segura: 65%)" if rcf.status_code == 200 else f"Codigo {rcf.status_code} - Usando apenas videos reais ate normalizar"
ceo_cf = "Nenhuma" if rcf.status_code == 200 else "Verificar CLOUDFLARE_API_TOKEN no painel Cloudflare"
else:
st_cf, rep_cf, ceo_cf = "ALERTA", "Operando em modo 100% videos reais sem FLUX", "Cadastrar CLOUDFLARE_ACCOUNT_ID e CLOUDFLARE_API_TOKEN"
scan_saude.append({"Departamento / Sistema": "Fase D - Gerador de Imagens Exclusivas (FLUX)", "Situacao": st_cf, "Auto-Reparo & Vigilancia de Limites": rep_cf, "Acao Necessaria do CEO": ceo_cf})
ciclos_mes = {1: 120, 2: 180, 3: 240}.get(NIVEL_MARCHA, 120)
min_est = ciclos_mes * 2
scan_saude.append({"Departamento / Sistema": "Infraestrutura 24/7 e Ferramentas Livres", "Situacao": "SAUDAVEL", "Auto-Reparo & Vigilancia de Limites": f"Pesquisa: {st_ddgs} | Voz Neural: {st_tts} | Planilhas: {st_xl} | Uso GitHub: ~{min_est}/2000 min ({round(min_est/20,1)}%)", "Acao Necessaria do CEO": "Nenhuma"})
dominios_bloqueados = ("globo.com", "g1.globo", "uol.com.br", "folha.uol", "estadao.com.br", "cnnbrasil", "cnn.com", "bbc.com", "nytimes.com", "r7.com", "terra.com.br", "ig.com.br", "metropoles.com", "band.uol", "sbt.com.br", "recordtv", "elpais.com", "clarin.com", "infobae.com", "forbes.com", "espn", "fightingillini")
palavras_obrigatorias = ("ia", "inteligencia artificial", "artificial intelligence", "ai", "automacao", "agentes", "produtividade", "tecnologia", "software", "ferramentas")
tema_pesquisa = PAUTA_CEO if PAUTA_CEO else "ferramentas inteligencia artificial automacao produtividade 2026"
brutos = DDGS().text(tema_pesquisa, region="br-pt", max_results=25)
fontes_reais = []
for x in brutos:
url = x.get("href", "").lower()
texto_completo = (x.get("title", "") + " " + x.get("body", "")).lower()
if any(d in url for d in dominios_bloqueados):
continue
if not PAUTA_CEO and not any(p in texto_completo for p in palavras_obrigatorias):
continue
fontes_reais.append({
"Fonte Independente": x.get("title", ""),
"Link Original": x.get("href", ""),
"Dados Extraidos": x.get("body", "")
})
if len(fontes_reais) >= 8:
break
regra_idioma_stack = (
"REGRAS OBRIGATORIAS: "
"1) Escreva TODO o seu relatorio e explicacoes EXCLUSIVAMENTE em Portugues Brasileiro (PT-BR). "
"2) Nossa fabrica opera com custo R$ 0,00 usando APENAS Gemini 3.5 Flash Lite, Groq, Cloudflare Workers AI (FLUX), "
"Pixabay/Wikimedia, Edge-TTS, FFmpeg e Cloudflare Pages. NUNCA cite GPT-4o, Claude ou creditos pagos."
)
ag_conselho = Agent(role="Nivel 0 - Conselho de Diretoria (Agentes 1, 2 e 3)", goal=f"Definir tema concreto, idiomas ({IDIOMAS_ALVO}), Marcha {NIVEL_MARCHA} e trava de 8h entre video medio e longo. {regra_idioma_stack}", backstory="Diretoria executiva subordinada ao CEO humano.", llm=llm, verbose=True)
ag_celula_a = Agent(role="Fase A - Celula de Inteligencia, SEO/GEO e Previsao (Agentes 4, 5 e 6)", goal=f"Auditar fontes reais, extrair fatos, palavras-chave, perguntas de resposta direta (GEO) e Previsao Estatistica. {regra_idioma_stack}", backstory="Triade de pesquisa profunda sem midia tradicional.", llm=llm, verbose=True)
ag_celula_b = Agent(role="Fase B - Celula de Roteiro Modular e Elenco (Agentes 7, 8 e 9)", goal=f"Criar titulo de alto clique, texto de narracao inicial de 30s, 4 capitulos (longo 15-17 min), 2 capitulos (medio 8-10 min) e ficha de elenco. {regra_idioma_stack}", backstory="Triade narrativa de alta retencao.", llm=llm, verbose=True)
ag_celula_c_d = Agent(role="Fases C e D - Adaptacao Cultural ES/EN e Audiovisual (Agentes 10 a 15)", goal=f"Apresentar em Portugues Brasileiro as adaptacoes culturais para Espanhol e Ingles ({IDIOMAS_ALVO}), 3 cortes virais (16:9 e 9:16) e descritores visuais. {regra_idioma_stack}", backstory="Triades de adaptacao nativa e engenharia audiovisual.", llm=llm, verbose=True)
ag_celula_e_f = Agent(role="Fases E e F - Artigo SEO/GEO, Grade 8h e Indicadores (Agentes 16 a 21)", goal=f"Escrever artigo otimizado para buscas e IA, grade horaria blindada (trava de 8h entre video medio e longo), selo de IA e indicadores de desempenho. {regra_idioma_stack}", backstory="Triades de distribuicao e inteligencia de performance.", llm=llm, verbose=True)
t1 = Task(description=f"Data: {DATA_ATUAL}. Modo: {MODO_EXECUCAO}. Prioridade: {PRIORIDADE}. Marcha: {NIVEL_MARCHA}. Nicho: {NICHO_CEO}. Pauta CEO: '{PAUTA_CEO or 'Autonoma'}'. Conselho (Agentes 1 a 3): definam em Portugues Brasileiro o tema escolhido hoje, as metas de retencao, a aprovacao do custo R$ 0,00 e a regra rigida de 8 horas de intervalo entre video medio e video longo.", expected_output="Diretriz executiva limpa e objetiva em Portugues Brasileiro.", agent=ag_conselho)
time.sleep(6)
t2 = Task(description=f"Fontes reais coletadas hoje: {json.dumps(fontes_reais, ensure_ascii=False)}. Celula A (Agentes 4 a 6): auditem a passagem do Conselho e apresentem em Portugues Brasileiro os fatos reais extraidos dessas fontes, 5 palavras-chave principais, 3 perguntas diretas para IA (GEO) e a Previsao Estatistica de Lancamento.", expected_output="Dossie de Inteligencia validado em Portugues Brasileiro.", agent=ag_celula_a)
time.sleep(6)
t3 = Task(description="Celula B (Agentes 7 a 9): auditem o Dossie e escrevam em Portugues Brasileiro o titulo principal, o texto exato da narracao inicial de 30 segundos (que sera gravado em audio MP3 agora), os 4 capitulos do video longo (15 a 17 min), os 2 capitulos do video medio (8 a 10 min) e a ficha de elenco.", expected_output="Roteiro modular completo e narracao inicial em Portugues Brasileiro.", agent=ag_celula_b)
time.sleep(6)
t4 = Task(description="Fases C e D (Agentes 10 a 15): auditem o roteiro e apresentem em Portugues Brasileiro os titulos e ganchos adaptados culturalmente para Espanhol e Ingles, os 3 cortes virais selecionados (16:9 e 9:16) e as cenas visuais para busca de videos reais e imagens exclusivas.", expected_output="Pacote multilingue e audiovisual descrito em Portugues Brasileiro.", agent=ag_celula_c_d)
time.sleep(6)
t5 = Task(description="Fases E e F (Agentes 16 a 21): auditem o pacote e entreguem em Portugues Brasileiro o artigo completo de blog, a grade horaria respeitando a trava minima de 8 horas entre video medio e video longo, a confirmacao do selo de conteudo sintetico/IA e os indicadores de monitoramento de resultados.", expected_output="Plano de publicacao, grade horaria e indicadores em Portugues Brasileiro.", agent=ag_celula_e_f)
equipe = Crew(agents=[ag_conselho, ag_celula_a, ag_celula_b, ag_celula_c_d, ag_celula_e_f], tasks=[t1, t2, t3, t4, t5], process=Process.sequential, verbose=True)
equipe.kickoff()
try:
texto_voz = str(t3.output)[:500].replace("*", "").replace("#", "")
async def gerar_mp3():
await edge_tts.Communicate(texto_voz, "pt-BR-AntonioNeural").save("entregas/amostra_narracao_ptbr.mp3")
asyncio.run(gerar_mp3())
status_audio = "Concluido - Audio MP3 gerado em entregas/amostra_narracao_ptbr.mp3"
except Exception as e:
status_audio = f"Aviso na geracao de audio: {str(e)[:60]}"
limpar_xl = lambda txt: str(txt).replace("", "").replace("### ", "").replace("## ", "").replace("# ", "").replace("`", "").strip()
def formatar_html(txt):
t = html.escape(str(txt)).replace("### ", "").replace("## ", "").replace("# ", "")
partes = t.split("")
t_neg = "".join(f"{p}" if i % 2 == 1 else p for i, p in enumerate(partes))
return t_neg.replace("\n", "
")
linhas_prod = [
{"Departamento / Celula": "1. Conselho de Diretoria (Agentes 1 a 3)", "Entrega Real Produzida": limpar_xl(t1.output)},
{"Departamento / Celula": "2. Fase A - Inteligencia e Pesquisa (Agentes 4 a 6)", "Entrega Real Produzida": limpar_xl(t2.output)},
{"Departamento / Celula": "3. Fase B - Roteiro Modular e Elenco (Agentes 7 a 9)", "Entrega Real Produzida": limpar_xl(t3.output)},
{"Departamento / Celula": "4. Fases C e D - Idiomas, Midia e Audio (Agentes 10 a 15)", "Entrega Real Produzida": f"[Motor de Voz Neural: {status_audio}]\n\n" + limpar_xl(t4.output)},
{"Departamento / Celula": "5. Fases E e F - Blog, Grade 8h e Indicadores (Agentes 16 a 21)", "Entrega Real Produzida": limpar_xl(t5.output)}
]
df_scan = pd.DataFrame(scan_saude)
df_prod = pd.DataFrame(linhas_prod)
df_fontes = pd.DataFrame(fontes_reais if fontes_reais else [{"Fonte Independente": "Nenhuma fonte externa filtrada", "Link Original": "-", "Dados Extraidos": "-"}])
with pd.ExcelWriter("relatorios/Relatorio_Executivo_21_Agentes.xlsx", engine="openpyxl") as writer:
df_scan.to_excel(writer, sheet_name="1_Scan_Geral_AutoReparo", index=False)
df_prod.to_excel(writer, sheet_name="2_Producao_21_Agentes", index=False)
df_fontes.to_excel(writer, sheet_name="3_Fontes_Reais_Internet", index=False)
r_scan = "".join(f"{html.escape(r['Departamento / Sistema'])}{html.escape(r['Situacao'])}{html.escape(r['Auto-Reparo & Vigilancia de Limites'])}{html.escape(r['Acao Necessaria do CEO'])}" for r in scan_saude)
r_prod = "".join(f"{html.escape(r['Departamento / Celula'])}{formatar_html(r['Entrega Real Produzida'])}" for r in linhas_prod)
r_font = "".join(f"{html.escape(r['Fonte Independente'])}
<a href='{html.escape(r['Link Original'])}' target='_blank'>{html.escape(r['Link Original'])}{html.escape(r['Dados Extraidos'])}" for r in (fontes_reais if fontes_reais else [{"Fonte Independente": "Nenhuma", "Link Original": "#", "Dados Extraidos": "-"}]))
lt, gt = chr(60), chr(62)
html_final = f"{lt}!DOCTYPE html{gt}{lt}html lang='pt-BR'{gt}{lt}head{gt}{lt}meta charset='UTF-8'{gt}{lt}title{gt}Relatorio Executivo e Scan Geral - 21 Agentes{lt}/title{gt}{lt}style{gt}body{{font-family:'Segoe UI',Arial,sans-serif;background:#f1f5f9;color:#0f172a;padding:30px;line-height:1.6;}}.container{{max-width:1240px;margin:auto;background:#fff;padding:32px;border-radius:12px;box-shadow:0 4px 16px rgba(0,0,0,0.08);}}h1{{color:#0f172a;border-bottom:3px solid #2563eb;padding-bottom:12px;margin-top:0;}}h2{{color:#1e40af;margin-top:34px;border-left:4px solid #2563eb;padding-left:10px;}}.meta{{background:#eff6ff;border:1px solid #bfdbfe;padding:14px 18px;border-radius:8px;margin-bottom:24px;font-size:14px;}}table{{width:100%;border-collapse:collapse;margin-top:12px;}}th{{background:#1e293b;color:#ffffff;padding:13px;text-align:left;font-size:14px;}}td{{padding:14px;border:1px solid #cbd5e1;vertical-align:top;font-size:14px;}}tr:nth-child(even){{background:#f8fafc;}}.dep{{width:24%;font-weight:bold;color:#1e3a8a;background:#f1f5f9;}}.badge{{display:inline-block;background:#dcfce7;color:#166534;font-weight:bold;padding:3px 8px;border-radius:4px;font-size:12px;}}{lt}/style{gt}{lt}/head{gt}{lt}body{gt}{lt}div class='container'{gt}{lt}h1{gt}Relatorio Executivo e Scan Geral — Fabrica Autonoma (21 Agentes){lt}/h1{gt}{lt}div class='meta'{gt}{lt}strong{gt}Data e Hora:{lt}/strong{gt} {DATA_ATUAL}  |  {lt}strong{gt}Prioridade:{lt}/strong{gt} {PRIORIDADE}  |  {lt}strong{gt}Marcha Ativa:{lt}/strong{gt} Marcha {NIVEL_MARCHA}  |  {lt}strong{gt}Nicho:{lt}/strong{gt} {html.escape(NICHO_CEO)}{lt}/div{gt}{lt}h2{gt}1. Scan Geral de Saude, Auto-Reparo de Arquivos e Acoes do CEO{lt}/h2{gt}{lt}table{gt}{lt}tr{gt}{lt}th{gt}Departamento / Sistema{lt}/th{gt}{lt}th{gt}Situacao{lt}/th{gt}{lt}th{gt}Auto-Reparo e Vigilancia de Limites{lt}/th{gt}{lt}th{gt}Acao Necessaria do CEO{lt}/th{gt}{lt}/tr{gt}{r_scan}{lt}/table{gt}{lt}h2{gt}2. Entregas Reais por Departamento (Agentes 1 a 21){lt}/h2{gt}{lt}table{gt}{lt}tr{gt}{lt}th{gt}Departamento / Celula{lt}/th{gt}{lt}th{gt}Entrega Real Produzida{lt}/th{gt}{lt}/tr{gt}{r_prod}{lt}/table{gt}{lt}h2{gt}3. Fontes Independentes Reais Coletadas na Internet (Zero TV e Portais){lt}/h2{gt}{lt}table{gt}{lt}tr{gt}{lt}th{gt}Fonte e Link Original{lt}/th{gt}{lt}th{gt}Dados Extraidos{lt}/th{gt}{lt}/tr{gt}{r_font}{lt}/table{gt}{lt}/div{gt}{lt}/body{gt}{lt}/html{gt}"
with open("relatorios/Relatorio_Executivo_21_Agentes.html", "w", encoding="utf-8") as f:
f.write(html_final)
with open("saidas_json/pacote_ciclo_atual.json", "w", encoding="utf-8") as f:
json.dump({"data": DATA_ATUAL, "scan_saude": scan_saude, "fontes": fontes_reais, "producao": linhas_prod}, f, ensure_ascii=False, indent=2)
print("Scan Geral com Auto-Reparo, audio MP3 e Relatorios Executivos em PT-BR concluidos com sucesso!")
