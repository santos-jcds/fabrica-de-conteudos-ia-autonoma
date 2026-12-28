const API_CEO = "https://fabrica-api-ceo.santos-jcds.workers.dev";
function getSenhaCEO() { let s = localStorage.getItem("ceo_key") || sessionStorage.getItem("ceo_key") || ""; if (!s) { s = prompt("Digite sua senha do Cofre CEO:") || ""; if (s) { localStorage.setItem("ceo_key", s); sessionStorage.setItem("ceo_key", s); } } return s; }
function setSenhaCEO(s) { sessionStorage.setItem("ceo_pass", s); }

function gerarSugestoesCopiloto(p) {
  const s = [];
  if (p.estudio === "2" && p.tipo_comando !== "RADAR_VIRAL_ESTUDIO2") {
    if (p.tipo_legenda !== "dinamica") s.push({ id: "leg", txt: "A) Ativar Legendas Dinâmicas Palavra por Palavra (+retenção no celular)", fn: x => { x.tipo_legenda = "dinamica"; } });
    if (!p.pos_e2 || p.pos_e2 === "padrao") s.push({ id: "pos", txt: "B) Ativar Auto-Ducking + Movimento Ken Burns + Thumbnail A/B PNG", fn: x => { x.pos_e2 = "ducking_kenburns"; } });
    if (!p.funil) s.push({ id: "fun", txt: "C) Incluir Chamada de Ação (CTA) para E-book / Canal no Pacote de Postagem", fn: x => { x.funil = "CTA_AUTOMATICO_CEO"; } });
  } else if (p.estudio === "3") {
    if (p.peca_estudio3 !== "audiobook_mp3") s.push({ id: "ab", txt: "A) Gerar também Audiobook MP3 + Audiograma em Vídeo MP4 (Reels/Shorts)", fn: x => { x.gerar_audiobook_extra = true; } });
    if (p.seo_geo !== "schema_llms") s.push({ id: "seo", txt: "B) Injetar Schema JSON-LD + llms.txt (Citação no ChatGPT/Google IA)", fn: x => { x.seo_geo = "schema_llms"; } });
    s.push({ id: "pin", txt: "C) Gerar Kit Visual Pin Pinterest (1000x1500 PNG) + E-book PDF Diagramado", fn: x => { x.gerar_kit_visual = true; } });
  } else if (p.estudio === "1" || !p.estudio) {
    s.push({ id: "ctx", txt: "A) Salvar Contexto Compartilhado para Estúdios 2 e 3 herdarem este nicho", fn: x => { x.salvar_contexto = true; } });
    s.push({ id: "pkg", txt: "B) Gerar Pacote Completo de Postagem Multi-Rede + Thumbnail A/B PNG", fn: x => { x.gerar_pacote_extra = true; } });
  }
  return s;
}

async function executarEnvioFinalCEO(payload, btnId, statusId) {
  const senha = getSenhaCEO();
  const btn = document.getElementById(btnId), st = document.getElementById(statusId);
  if (btn) btn.disabled = true;
  if (st) st.textContent = "Transmitindo ordem ao Cofre CEO e acionando Célula G...";
  try {
    const estId = location.pathname.includes("videos") ? "est2" : location.pathname.includes("textos") ? "est3" : location.pathname.includes("guia") ? "est4" : "est1"; const txtBruto = (payload.ordem || payload.pauta || payload.comando || payload.nicho || ""); payload.estudio = estId.replace("est",""); payload.pauta = `[ORIGEM:${estId}] ` + txtBruto; payload.ordem = payload.pauta; const r = await fetch(API_CEO + "/disparar", { method: "POST", headers: { "Content-Type": "application/json", "X-Senha-CEO": senha }, body: JSON.stringify(payload) });
    const j = await r.json();
    if (st) {
      if (j.ok) {
        let seg = 0; const pref = location.pathname.includes("videos") ? "EST2_" : "EST3_";
        const urlChk = () => API_CEO + "/arquivo/" + pref + "Relatorio_Executivo.html?s=" + encodeURIComponent(getSenhaCEO()) + "&nocache=" + Date.now();
        let iniTxt = ""; fetch(urlChk()).then(r => r.ok ? r.text() : "").then(t => iniTxt = t).catch(()=>{});
        const iv = setInterval(async () => {
          seg++; const mm = String(Math.floor(seg/60)).padStart(2,"0"), ss = String(seg%60).padStart(2,"0");
          st.innerHTML = `<div style="background:#0f172a;border:2px solid #facc15;padding:10px;border-radius:8px;margin-top:8px"><b style="color:#facc15;font-size:16px">⏱ Tempo decorrido: ${mm}:${ss}</b> — <span style="color:#cbd5e1">33 Agentes produzindo na nuvem...</span></div>`;
          if (seg >= 30 && seg % 8 === 0) {
            try { const r = await fetch(urlChk()); if (r.ok) { const novo = await r.text(); if (novo && novo !== iniTxt) { clearInterval(iv); st.innerHTML = `<div style="background:#064e3b;border:2px solid #10b981;padding:10px;border-radius:8px;margin-top:8px"><b style="color:#34d399;font-size:16px">✅ OK! Material Pronto em ${mm}:${ss}</b> — Carregado na Sala de Revisão Isolada abaixo!</div>`; if (typeof carregarMidiaEstudio === "function") carregarMidiaEstudio(pref === "EST2_" ? "vid" : "rel", pref); } } } catch(e) {}
          }
        }, 1000);
      } else { st.textContent = "Erro: " + (j.msg || r.status); }
    }
  } catch (e) { if (st) st.textContent = "Falha de rede: " + e.message; } finally { if (btn) btn.disabled = false; }
}
function dispararOrdemCEO(payload, btnId, statusId) {
  if (!getSenhaCEO()) { alert("Desbloqueie o Painel na página inicial primeiro."); return; }
  const sugs = gerarSugestoesCopiloto(payload);
  if (!sugs.length) { executarEnvioFinalCEO(payload, btnId, statusId); return; }
  let box = document.getElementById("modalCopilotoCEO");
  if (!box) { box = document.createElement("div"); box.id = "modalCopilotoCEO"; document.body.appendChild(box); }
  box.style.cssText = "position:fixed;inset:0;background:rgba(0,0,0,.78);display:flex;align-items:center;justify-content:center;z-index:9999;padding:16px";
  const itens = sugs.map((s, i) => `<label style="display:flex;gap:8px;align-items:center;margin:8px 0;color:#e2e8f0;cursor:pointer"><input type="checkbox" class="chk-cop" data-idx="${i}" checked style="width:18px;height:18px"><span>${s.txt}</span></label>`).join("");
  box.innerHTML = `<div style="background:#111827;border:2px solid #f59e0b;border-radius:12px;max-width:540px;width:100%;padding:20px;color:#fff"><h3 style="margin-top:0;color:#fbbf24">💡 Copiloto Proativo da Fábrica</h3><p style="font-size:13px;color:#cbd5e1">Selecione quais melhorias extras deseja agregar neste trabalho (marque todas, algumas ou nenhuma):</p>${itens}<div style="display:flex;gap:8px;margin-top:16px"><button id="btnCopOk" style="flex:1;background:#059669;color:#fff;border:none;padding:10px;border-radius:8px;font-weight:700;cursor:pointer">✅ Aplicar Selecionadas & Produzir</button><button id="btnCopSkip" style="background:#374151;color:#fff;border:none;padding:10px;border-radius:8px;cursor:pointer">Seguir Original</button></div></div>`;
  document.getElementById("btnCopOk").onclick = () => { document.querySelectorAll(".chk-cop:checked").forEach(el => sugs[el.dataset.idx].fn(payload)); box.remove(); executarEnvioFinalCEO(payload, btnId, statusId); };
  document.getElementById("btnCopSkip").onclick = () => { box.remove(); executarEnvioFinalCEO(payload, btnId, statusId); };
}




window.addEventListener("DOMContentLoaded", () => {
  const isE2 = location.pathname.includes("videos"), isE3 = location.pathname.includes("textos");
  if (!isE2 && !isE3) return;
  const pref = isE2 ? "EST2_" : "EST3_";
  const box = document.createElement("div");
  box.className = "card"; box.style.cssText = "border:2px solid #10b981;margin-top:18px";
  box.innerHTML = `<h2 style="color:#34d399;margin-top:0">🛡️ Sala de Revisão Isolada — ${isE2 ? "Estúdio 2 (Vídeos & Imagens)" : "Estúdio 3 (Textos & Áudio)"}</h2>
  <p style="font-size:13px;color:#94a3b8">Espaço 100% independente via Cofre CEO. Confira, ajuste ou baixe os arquivos exclusivos deste estúdio:</p>
  <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px">
    <button onclick="carregarMidiaEstudio('vid','${pref}')" style="width:auto;background:#2563eb">▶ Assistir Vídeo (1080p)</button>
    <button onclick="carregarMidiaEstudio('rel','${pref}')" style="width:auto;background:#059669">📄 Relatório deste Estúdio</button>
    <button onclick="carregarMidiaEstudio('aud','${pref}')" style="width:auto;background:#7c3aed">🎧 Ouvir Áudio / Audiobook</button>
    <button onclick="window.scrollTo({top:0,behavior:'smooth'})" style="width:auto;background:#d97706">🔄 Ajustar & Regerar</button>
    <button onclick="baixarArqEstudio('${pref}VIDEO_MESTRE_REVISAO_CEO.mp4','VIDEO_MESTRE_REVISAO_CEO.mp4')" style="width:auto;background:#1e40af">⬇ Baixar MP4</button>
    <button onclick="baixarArqEstudio('${pref}THUMBNAIL_AB_CEO.png','THUMBNAIL_AB_CEO.png')" style="width:auto;background:#b45309">🖼 Thumb PNG</button>
    <button onclick="baixarArqEstudio('${pref}EBOOK_COMERCIAL_CEO.pdf','EBOOK_COMERCIAL_CEO.pdf')" style="width:auto;background:#dc2626">📕 E-book PDF</button>
    <button onclick="baixarArqEstudio('${pref}PACOTE_POSTAGEM_CEO.txt','PACOTE_POSTAGEM_CEO.txt')" style="width:auto;background:#0284c7">📋 Pacote Postagem</button>
  </div><div id="visorEstudio" style="background:#0b0f19;padding:12px;border-radius:8px"></div>`;
  document.body.appendChild(box);
});
function urlWorkerCEO(arq) { return API_CEO + "/arquivo/" + arq + "?s=" + encodeURIComponent(getSenhaCEO()) + "&nocache=" + Date.now(); }
function baixarArqEstudio(arqPref, arqFallback) { window.open(urlWorkerCEO(arqPref) + "&dl=1", "_blank"); }
async function carregarMidiaEstudio(t, pref) {
  const v = document.getElementById("visorEstudio");
  v.innerHTML = "<p style='color:#facc15'>Carregando diretamente do Cofre CEO...</p>";
  if (t === "vid") { v.innerHTML = `<video controls autoplay style="width:100%;max-height:480px;border-radius:8px" src="${urlWorkerCEO(pref + 'VIDEO_MESTRE_REVISAO_CEO.mp4')}" onerror="this.onerror=null;this.src='${urlWorkerCEO('VIDEO_MESTRE_REVISAO_CEO.mp4')}'"></video>`; return; }
  if (t === "aud") { v.innerHTML = `<audio controls autoplay style="width:100%" src="${urlWorkerCEO(pref + 'AUDIOBOOK_COMPLETO_CEO.mp3')}" onerror="this.onerror=null;this.src='${urlWorkerCEO('AUDIOBOOK_COMPLETO_CEO.mp3')}'"></audio>`; return; }
  let r = await fetch(urlWorkerCEO(pref + "Relatorio_Executivo.html"));
  if (!r.ok) r = await fetch(urlWorkerCEO("Relatorio_Executivo_24_Agentes.html"));
  const h = await r.text();
  v.innerHTML = `<iframe style="width:100%;height:520px;border:none;background:#fff;border-radius:8px" srcdoc="${h.replace(/"/g, '&quot;')}"></iframe>`;
}

async function verificarAlertasPreventivosCEO() {
  try {
    const u1 = "https://githubusercontent.com" + Date.now();
    const u2 = "https://githubusercontent.com" + Date.now();
    const [r1, r2] = await Promise.all([fetch(u1).catch(()=>null), fetch(u2).catch(()=>null)]);
    const t1 = r1 && r1.ok ? (await r1.text()).trim() : "";
    const t2 = r2 && r2.ok ? (await r2.text()).trim() : "";
    let box = document.getElementById("painel_alertas_preventivos_ceo");
    if (!box) {
      const cron = document.querySelector("[id*='cron'], .cronometro, #status_fabrica") || document.body.firstElementChild;
      box = document.createElement("div");
      box.id = "painel_alertas_preventivos_ceo";
      box.style.cssText = "margin:10px auto;max-width:960px;padding:12px 16px;border-radius:10px;font-family:sans-serif;font-size:13px;line-height:1.5;display:none;";
      if (cron && cron.parentNode) cron.parentNode.insertBefore(box, cron.nextSibling);
    }
    if (t2) {
      box.style.display = "block";
      box.style.background = "#3b0d0c";
      box.style.border = "1px solid #ef4444";
      box.style.color = "#fecaca";
      box.innerText = t2;
    } else if (t1) {
      box.style.display = "block";
      box.style.background = "#3b2606";
      box.style.border = "1px solid #f59e0b";
      box.style.color = "#fde68a";
      box.innerText = t1;
    }
  } catch (e) {}
}
setInterval(verificarAlertasPreventivosCEO, 12000);


let _ultimoRunConcluido = "";
setInterval(async () => {
  try {
    const k = localStorage.getItem("ceo_key") || "";
    if (!k) return;
    const wUrl = "https://fabrica-api-ceo.santos-jcds." + "workers.dev";
    const r = await fetch(wUrl + "/status?s=" + encodeURIComponent(k));
    if (!r.ok) return;
    const st = await r.json();
    if (st.status === "completed") {
      if (window._cronInterval) { clearInterval(window._cronInterval); window._cronInterval = null; }
      if (window.timerInterval) { clearInterval(window.timerInterval); window.timerInterval = null; }
      document.querySelectorAll("[id*='cron'], .cronometro").forEach(el => {
        if (el.textContent && el.textContent.includes(":")) {
          el.style.color = st.conclusion === "success" ? "#10b981" : "#ef4444";
        }
      });
      if (st.updated_at && st.updated_at !== _ultimoRunConcluido) {
        _ultimoRunConcluido = st.updated_at;
        const isE2 = location.pathname.includes("videos");
        const isE3 = location.pathname.includes("textos");
        if (typeof carregarMidiaEstudio === "function" && (isE2 || isE3)) {
          carregarMidiaEstudio(isE2 ? "vid" : "rel", isE2 ? "EST2_" : "EST3_");
        }
      }
    }
  } catch (e) {}
}, 8000);
