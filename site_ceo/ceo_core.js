const API_CEO = "https://fabrica-api-ceo.santos-jcds.workers.dev";
function getSenhaCEO() { let s = sessionStorage.getItem("ceo_pass") || localStorage.getItem("ceo_senha") || localStorage.getItem("senha_ceo") || localStorage.getItem("ceo_pass") || ""; if (!s) { s = prompt("Digite sua senha do Cofre CEO:") || ""; if (s) { sessionStorage.setItem("ceo_pass", s); localStorage.setItem("ceo_pass", s); } } return s; }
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
    const r = await fetch(API_CEO, { method: "POST", headers: { "Content-Type": "application/json", "X-CEO-Senha": senha }, body: JSON.stringify(payload) });
    const j = await r.json();
    if (st) st.textContent = j.ok ? "Ordem aceita e retida para Revisão CEO." : ("Erro: " + (j.msg || r.status));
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


