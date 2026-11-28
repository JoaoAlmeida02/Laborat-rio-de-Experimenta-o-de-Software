"""Testes offline de scripts/impacto.py."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from impacto import (  # noqa: E402
    capacidade_extra, frase_custo, indicadores_exposicao, indicadores_rq1_rq2, indicadores_rq3,
    medianas_km, montar, numero_grande, percentual_sites_sem_correcao, resumo_rq3, variacao_percentual,
)

EVIDENCIAS = pd.DataFrame({
    "ramo": ["7.4", "8.0", "8.1", "8.2", "8.3", "8.4", "8.5"],
    "recebeu_correcao_php2shell": ["não", "não", "não", "sim", "sim", "sim", "sim"],
})


def test_percentual_sites_sem_correcao_bate_com_a_conta_manual():
    # 7 + 5 + 4 inteiros (32,2) + 67,9% × (8.0 + 8.1 = 18,3%) = 44,6257
    assert percentual_sites_sem_correcao(EVIDENCIAS) == pytest.approx(32.2 + 67.9 * 18.3 / 100)


def test_versao_principal_com_algum_ramo_corrigido_nao_conta_inteira():
    evid = pd.DataFrame({"ramo": ["7.4", "8.0"], "recebeu_correcao_php2shell": ["sim", "não"]})
    maiores = {"8": 50.0, "7": 50.0}
    php8 = {"8.0": 10.0, "8.1": 90.0}
    assert percentual_sites_sem_correcao(evid, maiores, php8) == pytest.approx(5.0)


def test_numero_grande():
    assert numero_grande(22_600_000) == "22,6 milhões"
    assert numero_grande(1_407_362_567) == "1,41 bilhão"
    assert numero_grande(2_500_000_000) == "2,50 bilhões"


def test_exposicao_sem_evidencias_fica_aguardando():
    linhas = indicadores_exposicao(None, None)
    assert linhas[0]["situacao"] == "aguardando dados"


CORRECOES = pd.DataFrame({
    "distribuidor": ["Debian", "Ubuntu", "Rocky", "AWS", "Azure", "Alpine"],
    "incluir_analise": ["sim", "sim", "sim", "sim", "sim", "não"],
    "evento": ["1", "1", "1", "1", "0", ""],
    "tempo_dias": ["0", "0", "1", "9", "34", ""],
    "dias_ate_ultima_correcao": ["0", "0", "23", "9", "", ""],
    "precisao_data": ["exata", "exata", "exata", "limite_superior", "", ""],
    "pendentes": ["", "0", "", "", "", ""],
    "data_corte": ["2026-11-24"] * 6,
}).astype(str).replace("nan", "")


def test_resumo_rq3():
    r = resumo_rq3(CORRECOES.assign(pendentes=["", "0", "", "2", "", ""]))
    assert (r["n"], r["corrigiram"], r["dia0"], r["ate7"]) == (5, 4, 2, 3)
    assert r["censurados"] == ["Azure"] and r["fora"] == ["Alpine"]
    assert r["mais_lento"] == ("AWS", 9, "limite_superior")
    assert r["cobertura_max"] == ("Rocky", 23)
    assert (r["pendentes"], r["com_pendentes"]) == (2, ["AWS"])


def test_indicadores_rq3_textos():
    km = pd.DataFrame({"analise": ["Principal", "Principal", "Principal"], "grupo": ["Geral", "Geral", "Nuvem"],
                       "mediana_dias": [0.0, 0.0, 9.0], "ic95_mediana_inferior": [0.0, 0.0, 1.0],
                       "ic95_mediana_superior": [1.0, 1.0, np.nan], "n": [5, 5, 2]})
    assert medianas_km(km) == {"Geral": (0.0, 0.0, 1.0, 5), "Nuvem": (9.0, 1.0, pytest.approx(np.nan, nan_ok=True), 2)}
    leituras = [l["leitura"] for l in indicadores_rq3(CORRECOES, km)]
    assert any("2 de 5 distribuidores (40%)" in t for t in leituras)
    assert any("AWS" in t and "limite superior" in t for t in leituras)
    assert any("no próprio dia do anúncio" in t for t in leituras)
    assert any("em até 9 dias" in t and "não estimável" in t for t in leituras)


def test_variacao_e_capacidade():
    assert variacao_percentual(-10, 200) == -5
    assert math.isnan(variacao_percentual(1, 0))
    assert capacidade_extra(-20) == pytest.approx(25)  # perder 20% da vazão exige 25% mais servidores
    assert capacidade_extra(3) == 0


def test_frase_custo():
    assert "equivalente" in frase_custo("correção (x)", "latência p95", 1.0, "equivalente")
    assert "aumentou 7,5%" in frase_custo("correção (x)", "latência p95", 7.5, "não equivalente")
    assert "não foi possível concluir" in frase_custo("correção (x)", "latência p95", 2, "inconclusivo")


def test_rq1_rq2_sem_resultados_fica_aguardando():
    linhas = indicadores_rq1_rq2(None)
    assert len(linhas) == 4 and all(l["situacao"] == "aguardando dados" for l in linhas)


def _tost(conclusao_rps="não equivalente", diferenca_rps=-20.0, avisos=""):
    base = dict(endpoint="geral", referencia=100.0, ic90_inferior=-1.0, ic90_superior=1.0, avisos=avisos)
    return pd.DataFrame([
        dict(base, metrica="p95_ms", contraste="T1 vs T3", diferenca=1.0, conclusao="equivalente"),
        dict(base, metrica="rps", contraste="T1 vs T3", diferenca=diferenca_rps, conclusao=conclusao_rps),
        dict(base, metrica="p95_ms", contraste="T1 vs T2", diferenca=0.5, conclusao="equivalente"),
        dict(base, metrica="rps", contraste="T1 vs T2", diferenca=0.0, conclusao="inconclusivo"),
    ])


def test_rq1_rq2_com_resultados():
    linhas = indicadores_rq1_rq2(_tost())
    por_indicador = {l["indicador"]: l for l in linhas}
    p95 = por_indicador["Efeito da correção (8.4.26 → 8.4.27) na latência p95"]
    assert (p95["valor"], p95["situacao"]) == (1.0, "calculado")
    extra = por_indicador["Capacidade extra necessária com a correção (8.4.26 → 8.4.27)"]
    assert extra["valor"] == pytest.approx(25.0)
    assert not any("Capacidade" in l["indicador"] and "mitigação" in l["indicador"] for l in linhas)


def test_rq1_rq2_com_dados_do_piloto_fica_provisorio():
    linhas = indicadores_rq1_rq2(_tost(avisos="DADOS DO PILOTO: sem poder estatístico"))
    assert all(l["situacao"] == "provisório" for l in linhas)


def test_integracao_com_a_saida_real_de_analise_rq1_rq2():
    """Gera o TOST com a função do João e confere que o impacto.py entende o formato."""
    from analise_rq1_rq2 import TRATAMENTOS, analisar

    rng = np.random.default_rng(42)
    linhas = []
    for t, (versao, mitig) in TRATAMENTOS.items():
        for rep in range(1, 7):
            linhas.append(dict(execucao_id=f"{t}_{rep}", tratamento=t, php_version=versao, mitigacao=mitig,
                               repeticao=rep, endpoint="geral",
                               rps=100 * rng.normal(1, .01), p50_ms=20 * rng.normal(1, .01),
                               p95_ms=50 * rng.normal(1, .01), p99_ms=80 * rng.normal(1, .01),
                               mem_php_media_mb=60.0, mem_php_pico_mb=70.0, taxa_erro=0.0))
    _, _, tost = analisar(pd.DataFrame(linhas))
    resultado = indicadores_rq1_rq2(tost)
    assert len(resultado) >= 4
    assert all(l["situacao"] == "calculado" for l in resultado)
    assert all(abs(l["valor"]) < 5 for l in resultado if "Efeito" in l["indicador"])


def test_montar_tem_todas_as_colunas():
    tabela = montar(EVIDENCIAS, None, CORRECOES, None, None)
    assert list(tabela.columns)[:3] == ["secao", "indicador", "valor"]
    assert set(tabela.secao) == {"Exposição", "RQ3", "RQ1", "RQ2"}
