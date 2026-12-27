import os, psutil
from tenacity import retry, stop_after_attempt, wait_exponential

def verificar_saude_hardware(etapa="Execucao Geral"):
    mem = psutil.virtual_memory()
    uso_pct = mem.percent
    livre_gb = round(mem.available / (1024**3), 2)
    alerta = None
    if uso_pct >= 75.0:
        alerta = (
            f"ALERTA PREVENTIVO DE MEMORIA ({etapa}): RAM em {uso_pct}% (livre: {livre_gb} GB).\n"
            "OPCOES PARA CONTINUAR COM SEGURANCA:\n"
            "  Opcao A: Prosseguir automaticamente em modo leve (sem recorte neural pesado).\n"
            "  Opcao B: Dividir lotes grandes em blocos de 2 a 3 videos por vez.\n"
            "  Opcao C: Consultar o Comite Multi-IA no Estudio 4 para otimizar o pedido."
        )
        os.makedirs("relatorios", exist_ok=True)
        for fn in ["relatorios/ALERTA_PREVENTIVO_CEO.txt", "relatorios/EST2_ALERTA_PREVENTIVO_CEO.txt", "relatorios/EST3_ALERTA_PREVENTIVO_CEO.txt"]:
            open(fn, "w", encoding="utf-8").write(alerta)
    return {"ok": uso_pct < 90.0, "ram_pct": uso_pct, "livre_gb": livre_gb, "alerta": alerta}

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def chamada_segura_com_retentativa(fn, *args, **kwargs):
    return fn(*args, **kwargs)
