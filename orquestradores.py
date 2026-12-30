"""7 agentes orquestradores (45 CrewAI + 7 = 52 agentes)."""

MODELO_POR_PAPEL = {
    "raciocinio": "groq/deepseek-r1-distill-llama-70b",
    "rapido": "gemini/gemini-2.5-flash",
    "criativo": "groq/llama-3.3-70b-versatile",
}

def diretor_voz(pedido):
    return {"agente": "Diretor de Voz", "motor": "edge-tts", "voz": pedido.get("voz_ceo", "pt-BR-AntonioNeural")}

def diretor_imagem(pedido):
    return {"agente": "Diretor de Imagem", "metodo": "busca_semantica_e5_large"}

def diretor_legenda(pedido):
    return {"agente": "Diretor de Legenda", "metodo": "srt_nativo"}

def diretor_avatar(pedido):
    return {"agente": "Diretor de Avatar", "metodo": "nenhum"}

def diretor_motion(pedido):
    return {"agente": "Diretor de Motion", "metodo": "ffmpeg_puro"}

def diretor_render(pedido):
    return {"agente": "Diretor de Render", "formato": pedido.get("formato_video", "9:16_30s")}

def orquestrador_producao(pedido):
    return {
        "agente": "Orquestrador de Producao",
        "decisoes": {
            "voz": diretor_voz(pedido),
            "imagem": diretor_imagem(pedido),
            "legenda": diretor_legenda(pedido),
            "avatar": diretor_avatar(pedido),
            "motion": diretor_motion(pedido),
            "render": diretor_render(pedido),
        },
    }
