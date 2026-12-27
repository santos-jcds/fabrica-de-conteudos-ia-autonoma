import os
from telemetria_preventiva import verificar_saude_hardware

def recortar_fundo_imagem_unica(caminho_entrada, caminho_saida):
    saude = verificar_saude_hardware("Recorte Neural rembg (1 Imagem)")
    if not saude["ok"]:
        raise RuntimeError(saude["alerta"] or "RAM insuficiente para recorte neural.")
    from rembg import remove
    with open(caminho_entrada, "rb") as i, open(caminho_saida, "wb") as o:
        o.write(remove(i.read()))
    return caminho_saida

def transcrever_audio_precisao(caminho_mp3):
    saude = verificar_saude_hardware("Sincronia Acustica faster-whisper")
    if not saude["ok"]:
        return []
    from faster_whisper import WhisperModel
    modelo = WhisperModel("base", device="cpu", compute_type="int8")
    segs, _ = modelo.transcribe(caminho_mp3, word_timestamps=True)
    return [{"inicio": s.start, "fim": s.end, "texto": s.text.strip()} for s in segs]
