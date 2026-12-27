import glob
import os
import py_compile


def test_compilacao_todos_scripts():
    for f in glob.glob("*.py"):
        py_compile.compile(f, doraise=True)

def test_isolamento_estudios_sem_heranca():
    fa = open("fabrica_24_agentes.py", encoding="utf-8").read()
    assert "ctx = carregar_contexto_estudio1()" not in fa
    assert "europe city" not in fa

def test_crewai_fail_fast_ativo():
    oc = open("orquestrador_crewai.py", encoding="utf-8").read()
    assert "REPROVADO_AUDITORIA:" in oc
    assert "DIAGNOSTICO_ERRO_CREWAI.txt" in oc

def test_4_paginas_existem():
    for p in ["index.html", "videos.html", "textos.html", "guia.html", "ceo_core.js", "sw.js"]:
        assert os.path.exists(os.path.join("site_ceo", p))

def test_tamanho_minimo_arquivos_criticos():
    assert os.path.getsize('fabrica_24_agentes.py') > 10000
    assert os.path.getsize('orquestrador_crewai.py') > 5000

def test_modulos_blindagem_ativos():
    for m in ['telemetria_preventiva.py', 'motores_especializados.py', 'auto_reparo_ceo.py', 'mcp_config.json']:
        assert os.path.exists(m)

def test_modulos_producao_integros():
    for m in ['estudio2_avancado.py','estudio3_avancado.py','fabrica_producao_midia.py','roteador_estudios.py']:
        assert os.path.getsize(m) > 200
