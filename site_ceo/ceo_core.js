const API_CEO = "https://fabrica-api-ceo.santos-jcds.workers.dev";
function getSenhaCEO() { return sessionStorage.getItem("ceo_pass") || ""; }
function setSenhaCEO(s) { sessionStorage.setItem("ceo_pass", s); }
async function dispararOrdemCEO(payload, btnId, statusId) {
  const senha = getSenhaCEO();
  if (!senha) { alert("Desbloqueie o Painel na página inicial primeiro."); return; }
  const btn = document.getElementById(btnId);
  const st = document.getElementById(statusId);
  if (btn) btn.disabled = true;
  if (st) st.textContent = "Transmitindo ordem ao Cofre CEO e acionando Célula G...";
  try {
    const r = await fetch(API_CEO, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CEO-Senha": senha },
      body: JSON.stringify(payload)
    });
    const j = await r.json();
    if (st) st.textContent = j.ok ? "Ordem aceita e retida para Revisão CEO." : ("Erro: " + (j.msg || r.status));
  } catch (e) {
    if (st) st.textContent = "Falha de rede: " + e.message;
  } finally {
    if (btn) btn.disabled = false;
  }
}
