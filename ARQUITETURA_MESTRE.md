
ARQUITETURA_MESTRE.md (VERSÃO 7.1 — INTEGRAL E DEFINITIVA)


1. OBJETIVOS, ESCOPO DE NEGÓCIO E COMANDO SUPREMO

• Comando Supremo (CEO / Fundador): O usuário atua como CEO das empresas, inserindo pautas, nichos, idiomas e formatos diretamente via formulário de execução (workflow_dispatch / webhook) com prioridade máxima (priority: HIGH), assumindo precedência imediata sobre o monitoramento automático de tendências.
• Operação Autônoma Contínua (24/7): Enquanto o CEO não insere uma pauta manual, os 21 agentes operam de forma 100% autônoma em ciclos contínuos agendados (cron), iniciando pelo Conselho de Diretoria e pela Célula de Inteligência e Pesquisa.
• Idiomas: Português (PT-BR), Espanhol (ES - Regionalizado) e Inglês (EN - Regionalizado), sempre com transcriação/adaptação cultural (gírias, maneirismos, humor e referências geográficas), nunca tradução literal.
• Ativos Produzidos:
a) Vídeos Longos (16:9): Duração ideal de 15 a 17 minutos (produzidos em 3 a 4 capítulos modulares para manter profundidade, retenção e controle de contexto).
b) Vídeos Médios (16:9): Duração de 8 a 10 minutos (usados na fase de aceleração de canais novos e como reforço estratégico de tração e monetização mid-roll nas Marchas 2 e 3).
c) Cortes Virais (Shorts/Reels 30 a 60s): Extraídos automaticamente dos vídeos principais em DOIS formatos obrigatórios: Horizontal (1920x1080 - 16:9) e Vertical (1080x1920 - 9:16).
d) Ativos Web Estáticos: Artigos de blog completos (otimizados para SEO tradicional e GEO - Generative Engine Optimization), páginas institucionais de sites e páginas de vendas (Copywriting persuasivo + Schema JSON-LD) hospedados no Cloudflare Pages.
• Blindagem de Canais: Gestão de múltiplos canais separadamente via Brand Accounts (Contas de Marca) isoladas por nicho e idioma, vinculadas a uma conta matriz limpa.

2. STACK DE INFRAESTRUTURA E FERRAMENTAS (100% GRATUITO, OPEN-SOURCE & SEM CARTÃO)

• Motor de Execução & Agendamento 24/7: GitHub Actions (Repositório Privado — 2.000 minutos/mês gratuitos, sem cartão de crédito) executando Python 3.12, CrewAI, Kokoro/Edge-TTS e FFmpeg em ciclos agendados (cron) e sob demanda (workflow_dispatch).
• Cofre de Credenciais: GitHub Secrets criptografado (CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, GEMINI_API_KEY, GROQ_API_KEY, PIXABAY_API_KEY).
• Hospedagem Web: Cloudflare Pages + GitHub (sites estáticos ilimitados, até 500 builds/mês grátis, sem cartão) para blogs, sites e páginas de vendas.
• Inferência LLM (Cérebro): Google AI Studio (Gemini 3.5 Flash Lite / Pro) + Groq + Cloudflare Workers AI (pool gratuito com roteamento inteligente: modelos 70B+/Pro para direção/roteiro; modelos 7B/8B/Lite para extração e formatação).
• Orquestração e Filas: Python + CrewAI para orquestração hierárquica, debate cooperativo dos 21 agentes e controle rigoroso de velocidade (rate limit).
• Pesquisa e Extração Real: DuckDuckGo (ddgs) / SearXNG + Crawl4AI + yt-dlp (extração direta de dados reais do YouTube) + YouTube Data API v3 + Google Search Console / Cloudflare Web Analytics.
• Vozes e Áudio: Kokoro-82M + Edge-TTS + FFmpeg para narração neural multilíngue com controle de personagem, emoção, timbre e normalização (-14 LUFS).
• Mídia Visual Híbrida (Licença Comercial 100% Livre): Pixabay API / Wikimedia Commons (clipes reais em movimento 1080p) + Cloudflare Workers AI (flux-1-schnell para imagens exclusivas).
• Edição e Cortes: FFmpeg + OpenCV / MediaPipe para renderização automatizada, movimento de câmera (zoompan), legendas dinâmicas queimadas e cortes inteligentes 16:9 e 9:16.
• Distribuição Social: Publicação automatizada via APIs oficiais / Postiz nas Brand Accounts (YouTube, Instagram, Facebook).

3. GOVERNANÇA CORPORATIVA: CONSELHO + 6 CÉLULAS (21 AGENTES NO TOTAL)

A organização opera com exatamente 21 agentes divididos em 7 trios cooperativos (1 Conselho de Diretoria + 6 Células Operacionais).

3.1 Regras Universais de Operação (Portões de Qualidade, Contabilidade e Relatórios)

• Protocolo da Tríade (Auditoria de Entrada + Debate Cooperativo + Refinamento):
	1. Agente 1 (Auditor de Entrada & Controller): Inspeciona rigorosamente o pacote JSON recebido da fase anterior. Se houver dados faltantes, incoerências, datas falsas, mídia tradicional/TVs ou baixa qualidade, rejeita e devolve o pacote à célula anterior com um Relatório de Não-Conformidade (travado em max_retries = 2 para evitar loops infinitos). Se aprovar, junta-se aos dois colegas para executar e debater o trabalho da fase.
	2. Agente 2 (Especialista Executor Principal): Lidera a produção técnica da célula.
	3. Agente 3 (Especialista Crítico & Refinador): Contesta, complementa e eleva o padrão da entrega em debate ativo com os outros dois antes do empacotamento final.
• Contabilidade de Custos de Produção por Pacote: Todo pacote JSON carrega o cabeçalho de orçamento (tokens_llm, imagens_flux, minutos_actions, tempo_segundos). O Agente Auditor (Controller) de cada célula verifica o gasto acumulado na entrada, informa aos colegas o saldo disponível para a fase e registra o custo acrescido na saída, garantindo que nenhuma produção ultrapasse os limites gratuitos.
• Padrão de Entrega de Relatórios Executivos (HTML + Excel Espelhados): Todo relatório gerencial gerado pelos agentes deve ser exportado simultaneamente em HTML visual (para leitura no navegador Firefox) e em Excel (.xlsx), contendo exatamente as mesmas tabelas na mesma ordem, sem texto corrido prolixo, sem colchetes de código nas células e filtrando 100% de emissoras de TV, jornais ou grandes portais.

3.2 Organograma Completo dos 21 Agentes

• NÍVEL 0 — Conselho de Diretoria (3 Diretores, subordinados ao CEO/usuário):
	1. Diretor Executivo de Estratégia & Negócios (CEO Operacional): Define prioridades de nicho, equilíbrio entre idiomas e alinhamento estratégico.
	2. Diretor de Retenção, Produto & Audiência (CPO): Define o ângulo psicológico, ganchos de retenção e combinação semanal integrada entre vídeos curtos, médios e longos.
	3. Diretor de Qualidade, Risco & Eficiência Técnica (COO): Controla o teto de orçamento técnico por pacote, compliance das plataformas, variável NIVEL_MARCHA (1, 2 ou 3), proteção anti-spam e segurança das cotas gratuitas.
• FASE A — Célula de Inteligência, Mercado e SEO/GEO (3 Agentes -> Saída: Dossie_Inteligencia.json + HTML/Excel):
4. Auditor de Pauta & Controller: Valida viabilidade do tema, filtra criadores independentes reais (eliminando TVs e portais), verifica datas reais do sistema e controla o orçamento.
5. Minerador de Dados Profundos: Opera pesquisa web, Crawl4AI e yt-dlp para coletar fontes primárias e métricas reais de YouTube e Instagram.
6. Arquiteto de SEO, GEO & Previsão de Lançamento: Mapeia palavras-chave, perguntas diretas para citação em IAs (GEO - Answer-First) e gera a Previsão Estatística de Lançamento (combos semanais, retenção esperada, compartilhamentos, potencial de monetização em curtos/médios/longos, velocidade de início e efetividade de tração).
• FASE B — Célula de Arquitetura Narrativa e Roteiro Modular (3 Agentes -> Saída: Roteiro_Master_PT.json):
7. Auditor de Dossiê, Continuidade & Controller: Verifica densidade do dossiê (devolve à Fase A se estiver raso) e garante zero repetição temática ou entre capítulos.
8. Diretor de Capítulo (Fatiamento Modular): Estrutura o Master Outline em 3 a 4 capítulos (vídeos de 15 a 17 min) ou 2 capítulos (vídeos médios de 8 a 10 min) e define a ficha de elenco (cast_list).
9. Roteirista de Alta Retenção: Escreve o roteiro segmentado por unidades de fala, com marcações visuais e parâmetros de emoção/ritmo.
• FASE C — Célula de Transcriação Cultural Multilíngue (3 Agentes -> Saída: Roteiros_Multilingues.json):
10. Auditor Linguístico, Cultural & Controller: Confere integridade estrutural do roteiro original e valida a naturalidade das adaptações regionais.
11. Transcriador Nativo Espanhol (ES): Adapta gírias, maneirismos, humor e referências culturais para o público hispânico.
12. Transcriador Nativo Inglês (EN): Adapta expressões idiomáticas, ritmo e referências culturais para o público anglófono.
• FASE D — Célula de Engenharia Visual, Áudio e Mineração de Cortes (3 Agentes + Pipeline FFmpeg):
13. Auditor de Mídia, Sincronismo & Controller: Valida coerência entre elenco (cast_list), vozes, prompts visuais e integridade dos arquivos renderizados.
14. Diretor de Arte Híbrido (Vídeos Reais + FLUX): Define descritores para clipes reais (Pixabay/Wikimedia) e prompts consistentes para imagens exclusivas (FLUX).
15. Minerador de Cortes Virais (16:9 e 9:16): Analisa a transcrição com timestamps reais, seleciona os 3 a 4 melhores ganchos (30 a 60s) e comanda a extração dupla.
• FASE E — Célula de Blogs SEO/GEO, Sites e Distribuição Multi-Canal (3 Agentes):
16. Auditor de Publicação, Schemas & Controller: Verifica integridade dos links, marcação obrigatória de IA, espaçamento anti-canibalização e metadados antes da publicação.
17. Redator de Blog, Páginas & Copywriting: Gera artigos completos (SEO + Answer-First GEO + FAQ + JSON-LD Article/VideoObject), páginas de sites e páginas de vendas para o Cloudflare Pages.
18. Estrategista de Distribuição Social: Prepara títulos de alto CTR, descrições com timestamps, tags e agenda/executa postagens respeitando rigorosamente a trava de 8 horas entre vídeo médio e vídeo longo.
• FASE F — Célula de Inteligência de Performance, BI e Retroalimentação (3 Agentes -> Saída: Relatorio_BI.html/xlsx + Diretrizes ao Conselho):
19. Auditor de Métricas & Controller de BI: Coleta e normaliza dados reais de todas as plataformas (YouTube, Instagram, Facebook + Blogs, Sites e Páginas de Vendas), ponderando obrigatoriamente pelo tempo em que cada publicação ficou no ar (idade da publicação).
20. Analista de Velocidade de Tração & Conversão: Confronta a Previsão Estatística de Lançamento (Fase A) com o Desempenho Real Ajustado pelo Tempo.
21. Estrategista de Otimização & Retroalimentação: Identifica os padrões vencedores e envia diretrizes práticas de ajuste para o Conselho de Diretoria (Nível 0) e Célula A.

4. DIRETRIZES TÉCNICAS OBRIGATÓRIAS DE PRODUÇÃO

• Regra Rígida Anti-Canibalização de Publicações: Sempre que um canal publicar um vídeo médio (8 a 10 min) e um vídeo longo (15 a 17 min) no mesmo dia, os horários de publicação devem obrigatoriamente ter espaçamento mínimo de 8 horas (ex.: longo às 11h00 e médio às 19h00) ou ocorrer em dias alternados, evitando competição de impressões iniciais.
• Coerência de Elenco e Vozes (cast_list): Todo personagem recebe gênero, faixa etária e perfil físico obrigatórios. Vozes masculinas, femininas, jovens ou idosas devem corresponder estritamente à aparência visual gerada no FLUX (salvo exceções raras e intencionais de personagens não-binários especificadas no roteiro).
• Segmentação Emocional do Áudio: O roteiro nunca é enviado como texto corrido único ao TTS. Cada unidade de fala carrega metadados de personagem, emoção, velocidade e pitch, processados individualmente via Kokoro-82M / Edge-TTS + FFmpeg e concatenados com pausas dramáticas naturais.
• Pipeline Visual Híbrido (Licença Comercial 100% Livre & Custo Zero):
	• Camada 1 (Vídeos Reais): Clipes 1080p baixados via API oficial do Pixabay / Wikimedia Commons (uso comercial livre, sem royalties).
	• Camada 2 (Artes Exclusivas Animadas): Imagens geradas via flux-1-schnell com movimento contínuo de câmera (zoompan / Ken Burns) e transições via FFmpeg (zero tela estática).
	• Ritmo de Troca Visual: A cada 12 a 20 segundos nos vídeos longos/médios (16:9) e a cada 3 a 5 segundos nos cortes curtos (16:9 e 9:16).
	• Cortes Duplos Automáticos: Todo corte viral de 30 a 60s é renderizado pelo FFmpeg em 16:9 (1920x1080) e em 9:16 (1080x1920).
• Compliance de Plataformas: 100% dos vídeos publicados (longos, médios e curtos) devem ser assinalados como Conteúdo alterado ou sintético nas plataformas (YouTube, Instagram, Facebook).

5. PLANO DE ESCALA PROGRESSIVA (3 MARCHAS DE PRODUÇÃO)

• Marcha 1 (Aquecimento — Semanas 1 e 2 | Ciclos cron a cada 6 horas):
	• Volume por idioma (PT, ES, EN): 3 vídeos principais/semana (1 a 2 vídeos médios de 8–10 min + 1 longo de 15–17 min) + 6 a 8 Shorts/Reels/semana + 3 artigos/páginas/semana.
• Marcha 2 (Expansão — Semanas 3 e 4 | Ciclos cron a cada 4 horas):
	• Volume por idioma (PT, ES, EN): 5 vídeos longos (15–17 min)/semana + até 2 vídeos médios (8–10 min)/semana + 12 a 15 Shorts/Reels/semana + 5 artigos/páginas/semana.
• Marcha 3 (Capacidade Plena — Mês 2 em diante | Ciclos cron a cada 2–3 horas):
	• Volume por idioma (PT, ES, EN): 1 vídeo longo (15–17 min)/dia + até 3 vídeos médios (8–10 min)/semana (respeitando a trava de 8h) + 3 a 4 Shorts/Reels/dia + 1 artigo/página/dia.

6. MATRIZ DE CAPACIDADE CALIBRADA (USO: 65%–70% | RESERVA: 30%–35%)

• GitHub Actions (Repositório Privado): Limite 2.000 minutos/mês -> Uso ~288 a 900 min/mês (14% a 45% de uso, com 55% a 86% de reserva livre).
• Cloudflare Workers AI: Limite 10.000 Neurons/dia -> Meta ~6.500 Neurons/dia (65% uso / ~3.500 livres) via mix híbrido (vídeos reais Pixabay + imagens FLUX).
• APIs de LLM (Google AI Studio + Groq): Limite ~1.200 req/dia e 30 RPM -> Meta ~780 req/dia (65% uso / 35% livre) e máximo de 10 RPM (pausa de 6 segundos entre chamadas) controlado pelo Controller Auditor.
• Cloudflare Pages: Limite 500 builds/mês -> Meta ~320 builds/mês (64% uso / 36% livre) via agrupamento de commits por lote diário no GitHub.
