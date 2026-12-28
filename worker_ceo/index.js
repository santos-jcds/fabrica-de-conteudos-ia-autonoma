export default {
  async fetch(request, env) {
    const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type, X-Senha-CEO" };
    if (request.method === "OPTIONS") return new Response(null, { headers: cors });
    const url = new URL(request.url);
    if (request.method === "POST" && url.pathname === "/progresso") {
      const b = await request.json();
      await env.COFRE_CEO.put("PROG_VIVO", JSON.stringify(b));
      return new Response(JSON.stringify({ ok: true }), { headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (url.pathname === "/progresso") {
      const p = await env.COFRE_CEO.get("PROG_VIVO");
      return new Response(p || '{"etapa":0,"nome":"Aguardando","tempos":{}}', { headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (url.pathname === "/ordem-ativa") {
      const estQ = url.searchParams.get("est") || ""; const o = (estQ ? await env.COFRE_CEO.get("ORDEM_EST" + estQ) : null) || await env.COFRE_CEO.get("ORDEM_ATIVA");
      return new Response(o || "{}", { headers: { ...cors, "Content-Type": "application/json" } });
    }
    const senhaSalva = (await env.COFRE_CEO.get("SENHA_ATUAL")) || env.SENHA_CEO || "CEO2027Soberano";
    if (request.method === "POST" && url.pathname === "/esqueci-senha") {
      const cod = String(Math.floor(100000 + Math.random() * 900000));
      await env.COFRE_CEO.put("COD_REC", cod, { expirationTtl: 600 });
      const mcHost = ["api", "mailchannels", "net"].join(".");
      await fetch("https://" + mcHost + "/tx/v1/send", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          personalizations: [{ to: [{ email: "santos.jcds@gmail.com" }] }],
          from: { email: "seguranca@painel-de-controle-fabrica-ia.pages.dev", name: "Cofre CEO Fabrica IA" },
          subject: "Codigo de Recuperacao Soberana: " + cod,
          content: [{ type: "text/plain", value: "Seu codigo temporario de 6 digitos (valido por 10 min): " + cod }]
        })
      }).catch(() => {});
      return new Response(JSON.stringify({ ok: true, msg: "Codigo enviado para santos.jcds@gmail.com" }), { headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (request.method === "POST" && url.pathname === "/redefinir-por-codigo") {
      const b = await request.json();
      const codSalvo = await env.COFRE_CEO.get("COD_REC");
      if (!codSalvo || b.codigo !== codSalvo || !b.novaSenha) {
        return new Response(JSON.stringify({ ok: false, erro: "Codigo invalido ou expirado." }), { status: 400, headers: { ...cors, "Content-Type": "application/json" } });
      }
      await env.COFRE_CEO.put("SENHA_ATUAL", b.novaSenha);
      await env.COFRE_CEO.delete("COD_REC");
      return new Response(JSON.stringify({ ok: true }), { headers: { ...cors, "Content-Type": "application/json" } });
    }
        if (request.method === "POST" && url.pathname === "/progresso") {
      const b = await request.json();
      await env.COFRE_CEO.put("PROG_VIVO", JSON.stringify(b));
      return new Response(JSON.stringify({ ok: true }), { headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (url.pathname === "/progresso") {
      const p = await env.COFRE_CEO.get("PROG_VIVO");
      return new Response(p || '{"etapa":0,"nome":"Aguardando","tempos":{}}', { headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (url.pathname === "/ordem-ativa") {
      const estQ = url.searchParams.get("est") || ""; const o = (estQ ? await env.COFRE_CEO.get("ORDEM_EST" + estQ) : null) || await env.COFRE_CEO.get("ORDEM_ATIVA");
      return new Response(o || "{}", { headers: { ...cors, "Content-Type": "application/json" } });
    }
    const senhaReq = request.headers.get("X-Senha-CEO") || url.searchParams.get("s") || "";
    if (url.pathname !== "/" && senhaReq !== senhaSalva) {
      return new Response(JSON.stringify({ ok: false, erro: "Senha invalida" }), { status: 401, headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (request.method === "POST" && url.pathname === "/alterar-senha") {
      const b = await request.json();
      if (!b.novaSenha || b.novaSenha.length < 4) return new Response(JSON.stringify({ ok: false }), { status: 400, headers: cors });
      await env.COFRE_CEO.put("SENHA_ATUAL", b.novaSenha);
      return new Response(JSON.stringify({ ok: true }), { headers: { ...cors, "Content-Type": "application/json" } });
    }
    const apiHost = ["api", "github", "com"].join(".");
    const ghHeaders = { "Authorization": "token " + env.GITHUB_TOKEN + "", "Accept": "application/vnd.github+json", "User-Agent": "FabricaCEO", "Content-Type": "application/json" };
    const repo = "santos-jcds/fabrica-de-conteudos-ia-autonoma";
                    if (request.method === "POST" && url.pathname === "/disparar") {
      const body = await request.json();
      const ordemObj = { tipo_comando: body.tipo_comando || "PESQUISA DE MERCADO & RADAR", nicho: body.nicho || "", mercados: body.mercados || "", pauta: body.ordem || body.pauta || "", estudio: body.estudio || "1", modo_lote: body.modo_lote || "1", formato_video: body.formato_video || "16:9", voz_ceo: body.voz_ceo || "pt-BR-AntonioNeural|-6Hz|-5%", trilha_cco: body.trilha_cco || "Ambient Piano 01", estilo_visual: body.estilo_visual || "Clipes Reais 6 Fontes", motor_ia: body.motor_ia || "auto", peca_estudio3: body.peca_estudio3 || "Artigo SEO/GEO", departamentos: body.departamentos || [], ts: new Date().toISOString() };
      const estKey = "ORDEM_EST" + (ordemObj.estudio || "1"); await env.COFRE_CEO.put(estKey, JSON.stringify(ordemObj)); await env.COFRE_CEO.put("ORDEM_ATIVA", JSON.stringify(ordemObj));
      await env.COFRE_CEO.put("PROG_VIVO", JSON.stringify({ etapa: 0, nome: "Iniciando N0 Conselho...", tempos: {} }));
      await new Promise(r => setTimeout(r, 3500));
      const r = await fetch("https://" + apiHost + "/repos/" + repo + "/actions/workflows/452691090/dispatches", {
        method: "POST", headers: ghHeaders, body: JSON.stringify({ ref: "main", inputs: { estudio: String(ordemObj.estudio || "1") } })
      });
      return new Response(JSON.stringify({ ok: r.status === 204, status: r.status }), { headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (request.method === "POST" && url.pathname === "/progresso") {
      const b = await request.json();
      await env.COFRE_CEO.put("PROG_VIVO", JSON.stringify(b));
      return new Response(JSON.stringify({ ok: true }), { headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (url.pathname === "/progresso") {
      const p = await env.COFRE_CEO.get("PROG_VIVO");
      return new Response(p || '{"etapa":0,"nome":"Aguardando","tempos":{}}', { headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (url.pathname === "/ordem-ativa") {
      const estQ = url.searchParams.get("est") || ""; const o = (estQ ? await env.COFRE_CEO.get("ORDEM_EST" + estQ) : null) || await env.COFRE_CEO.get("ORDEM_ATIVA");
      return new Response(o || "{}", { headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (url.pathname === "/auditar-nuvem") {
      const arqs = ["orquestrador_crewai.py", "fabrica_24_agentes.py", "estudio2_avancado.py", "estudio3_avancado.py", "fabrica_producao_midia.py", "roteador_estudios.py", "telemetria_preventiva.py", "motores_especializados.py", "auto_reparo_ceo.py", "requirements.txt"];
      const lista = [];
      for (const a of arqs) {
        const ra = await fetch("https://" + apiHost + "/repos/" + repo + "/contents/" + a, { headers: ghHeaders });
        if (ra.ok) { const ja = await ra.json(); lista.push({ nome: a, ok: (ja.size || 0) > 100, bytes: ja.size || 0 }); }
        else { lista.push({ nome: a, ok: false, bytes: 0 }); }
      }
      const rr = await fetch("https://" + apiHost + "/repos/" + repo + "/actions/runs?per_page=3", { headers: ghHeaders });
      const jr = rr.ok ? await rr.json() : { workflow_runs: [] };
      const runs = (jr.workflow_runs || []).map(x => ({ nome: x.name, status: x.status, conclusao: x.conclusion || "em_andamento", data: x.updated_at }));
      return new Response(JSON.stringify({ ok: true, arquivos: lista, execucoes: runs }), { headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (url.pathname === "/status") {
      const r = await fetch("https://" + apiHost + "/repos/" + repo + "/actions/runs?per_page=1", { headers: ghHeaders });
      const data = await r.json();
      const run = (data.workflow_runs || [])[0] || {};
      return new Response(JSON.stringify({ status: run.status || "desconhecido", conclusion: run.conclusion || "", updated_at: run.updated_at || "" }), { headers: { ...cors, "Content-Type": "application/json" } });
    }
    if (url.pathname.startsWith("/arquivo/")) {
      const arq = url.pathname.replace("/arquivo/", "");
      const r = await fetch("https://" + apiHost + "/repos/" + repo + "/contents/relatorios/" + arq, { headers: { ...ghHeaders, "Accept": "application/vnd.github.raw" } });
      const ct = arq.endsWith(".html") ? "text/html; charset=utf-8" : (arq.endsWith(".mp4") ? "video/mp4" : "text/plain; charset=utf-8");
      const dl = url.searchParams.get("dl") === "1" ? { "Content-Disposition": "attachment; filename=\"" + arq + "\"" } : {}; return new Response(r.body, { headers: { ...cors, "Content-Type": ct, ...dl } });
    }
    return new Response(JSON.stringify({ ok: true, msg: "Acesso CEO Autorizado" }), { headers: { ...cors, "Content-Type": "application/json" } });
  }
};



