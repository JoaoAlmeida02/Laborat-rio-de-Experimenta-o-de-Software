"""Análises extras do dashboard, com dados sintéticos em memória."""
import json

import numpy as np
import pandas as pd
import pytest

from scripts.painel import (custo_capacidade, deriva, execucoes_atipicas, interacao, janela_cobertura,
                            ler_fases_k6, perfil_relativo, z_robusto)


def quadro(outlier=False):
    rng = np.random.default_rng(1)
    linhas = []
    for ordem, (t, v, m) in enumerate([("T1", "8.4.26", 0), ("T2", "8.4.26", 1),
                                       ("T3", "8.4.27", 0), ("T4", "8.4.27", 1)] * 6):
        linhas.append(dict(execucao_id=f"ord{ordem:02d}_{t}", ordem=ordem, tratamento=t, php_version=v,
                           mitigacao=m, endpoint="geral", rps=26 + rng.normal(0, .3),
                           p50_ms=380 + rng.normal(0, 3), p95_ms=745 + rng.normal(0, 5),
                           p99_ms=860 + rng.normal(0, 8), mem_php_media_mb=132 + ordem * .05,
                           mem_php_pico_mb=140 + rng.normal(0, 1)))
    df = pd.DataFrame(linhas)
    if outlier:
        df.loc[0, ["rps", "p95_ms"]] = [45, 360]
    return df


def test_z_robusto_ignora_mad_nulo():
    assert z_robusto([1, 1, 1]).eq(0).all()
    assert abs(z_robusto([1, 2, 3, 100]).iloc[-1]) > 10


def test_detecta_so_a_execucao_extrema():
    assert execucoes_atipicas(quadro(), 10).empty
    assert set(execucoes_atipicas(quadro(outlier=True), 10).execucao_id) == {"ord00_T1"}


def test_deriva_detecta_tendencia_na_memoria():
    rho, p = deriva(quadro(), "mem_php_media_mb")
    assert rho == pytest.approx(1) and p < .01


def test_interacao_tem_quatro_celulas_com_ic():
    i = interacao(quadro(), "rps")
    assert len(i) == 4 and (i.ic_inf < i.media).all() and (i.media < i.ic_sup).all()


def test_perfil_relativo_zera_a_referencia():
    p = perfil_relativo(quadro())
    assert p.loc["T1"].eq(0).all() and p.abs().max().max() < 5


def test_custo_capacidade():
    assert custo_capacidade(100, 2) == 0
    assert custo_capacidade(100, -50) == pytest.approx(100)


def test_janela_cobertura():
    rq3 = pd.DataFrame({"distribuidor": ["A", "B", "C"], "incluir_analise": ["sim", "sim", "não"],
                        "evento": [1, 0, 1], "dias_ate_primeira_correcao": [0, np.nan, 1],
                        "dias_ate_ultima_correcao": [21, np.nan, 2]})
    j = janela_cobertura(rq3)
    assert j.distribuidor.tolist() == ["A"] and j.janela_dias.iloc[0] == 21


def test_le_fases_k6(tmp_path):
    bruto = {"metricas_brutas_k6": {
        "http_req_waiting": {"values": {"avg": 90}}, "http_req_receiving": {"values": {"avg": 10}},
        "http_req_duration": {"values": {"avg": 100, "max": 300}},
        "data_received": {"values": {"count": 2048}}, "http_reqs": {"values": {"count": 2}}}}
    (tmp_path / "ord01_T1_rep01.json").write_text(json.dumps(bruto), encoding="utf-8")
    (tmp_path / "quebrado.json").write_text("{", encoding="utf-8")
    f = ler_fases_k6(tmp_path)
    assert f.execucao_id.tolist() == ["ord01_T1_rep01"]
    assert f["Processamento no servidor (TTFB)"].iloc[0] == 90 and f.kb_por_requisicao.iloc[0] == 1
