"""Busca semantica de midia para o Estudio 2.

Segmenta o roteiro em cenas, gera queries por cena e ranqueia midias
candidatas por similaridade semantica usando EmbeddingGemma 300M.
"""
import json
import os
import re

import numpy as np


_MODEL_CACHE = {}
_MODELO_DEFAULT = os.getenv(
    "BUSCA_SEMANTICA_MODELO",
    "intfloat/multilingual-e5-large",
)


def _carregar_modelo():
    if "model" in _MODEL_CACHE:
        return _MODEL_CACHE["model"]
    from sentence_transformers import SentenceTransformer
    modelo = SentenceTransformer(_MODELO_DEFAULT)
    _MODEL_CACHE["model"] = modelo
    return modelo


def segmentar_em_cenas(texto, max_cenas=8, min_chars=40):
    texto = (texto or "").strip()
    if not texto:
        return []
    paragrafos = [p.strip() for p in re.split(r"\n\s*\n|\n", texto) if p.strip()]
    if len(paragrafos) >= 2:
        cenas = paragrafos
    else:
        cenas = [s.strip() for s in re.split(r"(?<=[.!?])\s+", texto) if s.strip()]
    agrupadas = []
    for c in cenas:
        if agrupadas and len(agrupadas[-1]) < min_chars:
            agrupadas[-1] = (agrupadas[-1] + " " + c).strip()
        else:
            agrupadas.append(c)
    if len(agrupadas) > max_cenas:
        corte = max_cenas - 1
        agrupadas = agrupadas[:corte] + [" ".join(agrupadas[corte:])]
    return agrupadas


def gerar_queries_por_cena(cenas):
    queries = []
    for c in cenas:
        q = re.sub(r"\s+", " ", c).strip()[:400]
        queries.append(q)
    return queries


def embedar_textos(textos):
    if not textos:
        return np.zeros((0, 1024), dtype=np.float32)
    modelo = _carregar_modelo()
    vetores = modelo.encode(textos, normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(vetores, dtype=np.float32)


def _texto_da_midia(m):
    partes = []
    for k in ("titulo", "descricao", "tags", "termo"):
        v = m.get(k)
        if isinstance(v, (list, tuple)):
            partes.extend(str(x) for x in v if x)
        elif v:
            partes.append(str(v))
    return " ".join(partes).strip()


def rankear_midias(queries, midias, threshold=0.25, penalidade_repeticao=0.15):
    if not queries or not midias:
        return []
    q_emb = embedar_textos(["query: " + q for q in queries])
    m_textos = [_texto_da_midia(m) for m in midias]
    m_emb = embedar_textos(["passage: " + t for t in m_textos])
    usadas = set()
    resultado = []
    for i, q in enumerate(queries):
        sims = m_emb @ q_emb[i]
        for u in usadas:
            sims[u] -= penalidade_repeticao
        ordem = np.argsort(-sims)
        escolhida = None
        melhor_score = 0.0
        for idx in ordem:
            idx = int(idx)
            s = float(sims[idx])
            if s < threshold:
                break
            if idx in usadas:
                continue
            escolhida = idx
            melhor_score = s
            break
        if escolhida is None:
            resultado.append({"cena": i, "query": q, "midia": None, "score": 0.0})
        else:
            usadas.add(escolhida)
            resultado.append({
                "cena": i,
                "query": q,
                "midia": midias[escolhida],
                "score": round(melhor_score, 4),
            })
    return resultado


def montar_manifesto(roteiro, midias, max_cenas=8, threshold=0.25):
    cenas = segmentar_em_cenas(roteiro, max_cenas=max_cenas)
    queries = gerar_queries_por_cena(cenas)
    escolhas = rankear_midias(queries, midias, threshold=threshold)
    return {
        "versao": 1,
        "modelo": _MODELO_DEFAULT,
        "roteiro_len": len(roteiro or ""),
        "total_cenas": len(cenas),
        "total_midias_candidatas": len(midias),
        "escolhas": [
            {
                "cena": e["cena"],
                "query": e["query"],
                "score": e["score"],
                "midia_path": (e["midia"] or {}).get("path", ""),
                "midia_titulo": (e["midia"] or {}).get("titulo", ""),
                "midia_fonte": (e["midia"] or {}).get("fonte", ""),
            }
            for e in escolhas
        ],
    }


def salvar_manifesto(manifesto, saida):
    os.makedirs(os.path.dirname(saida), exist_ok=True)
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(manifesto, f, ensure_ascii=False, indent=2)
    return saida


if __name__ == "__main__":
    roteiro = (
        "Você prometeu que nunca mais viveria isso. E aconteceu de novo?\n"
        "Mudam as pessoas. Mudam as histórias. Mas a sensação de não ser valorizado parece voltar.\n"
        "Às vezes, o que é familiar influencia nossas escolhas.\n"
        "Antes de se culpar, observe: do que você precisa numa relação?"
    )
    midias = [
        {"path": "a.jpg", "titulo": "casal discutindo", "tags": ["relacionamento", "conflito"]},
        {"path": "b.jpg", "titulo": "mulher pensativa na janela", "tags": ["reflexao", "solidao"]},
        {"path": "c.jpg", "titulo": "paisagem de montanha", "tags": ["natureza", "viagem"]},
        {"path": "d.jpg", "titulo": "homem olhando no espelho", "tags": ["autoestima", "identidade"]},
    ]
    m = montar_manifesto(roteiro, midias, max_cenas=4)
    print(json.dumps(m, ensure_ascii=False, indent=2))
