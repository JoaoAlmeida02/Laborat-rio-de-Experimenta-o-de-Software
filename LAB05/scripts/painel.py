"""Análises extras usadas pelo dashboard (sem dependência do Streamlit).

Tudo aqui é função pura sobre DataFrames, para ser testável em memória.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

try:
    from .analise_rq1_rq2 import analisar
except ImportError:  # executado como script avulso
    from analise_rq1_rq2 import analisar

METRICAS_DESEMPENHO = ["rps", "p50_ms", "p95_ms", "p99_ms", "mem_php_media_mb", "mem_php_pico_mb"]
FASES_K6 = {"http_req_blocked": "Espera de conexão", "http_req_sending": "Envio",
            "http_req_waiting": "Processamento no servidor (TTFB)", "http_req_receiving": "Recebimento"}


def z_robusto(valores):
    """z baseado em mediana e MAD (resistente a outliers). MAD nulo devolve zeros."""
    valores = pd.Series(valores, dtype=float)
    mad = (valores - valores.median()).abs().median() * 1.4826
    if not mad or np.isnan(mad):
        return pd.Series(0.0, index=valores.index)
    return (valores - valores.median()) / mad


def execucoes_atipicas(df, limiar=3.5, metricas=("rps", "p50_ms", "p95_ms", "p99_ms")):
    """Execuções com |z robusto| acima do limiar em alguma métrica do endpoint geral, dentro do tratamento."""
    geral = df[df.endpoint.eq("geral")]
    linhas = []
    for tratamento, grupo in geral.groupby("tratamento"):
        for metrica in metricas:
            z = z_robusto(grupo[metrica])
            for indice in z[z.abs() > limiar].index:
                linhas.append(dict(execucao_id=grupo.at[indice, "execucao_id"], tratamento=tratamento,
                                   metrica=metrica, valor=grupo.at[indice, metrica],
                                   mediana_tratamento=grupo[metrica].median(), z_robusto=z[indice]))
    return pd.DataFrame(linhas, columns=["execucao_id", "tratamento", "metrica", "valor",
                                         "mediana_tratamento", "z_robusto"])


def equivalencia(df, margem=0.05, alfa=0.05, excluir=()):
    """Reexecuta a análise RQ1/RQ2 completa (ANOVA/ART + TOST com Holm) com margem e exclusões escolhidas."""
    base = df[~df.execucao_id.isin(list(excluir))]
    _, anova, tost = analisar(base, alfa=alfa, margem=margem)
    tost = tost.assign(diferenca_pct=tost.diferenca / tost.referencia * 100,
                       ic_inf_pct=tost.ic90_inferior / tost.referencia * 100,
                       ic_sup_pct=tost.ic90_superior / tost.referencia * 100)
    return anova, tost


def comparar_sensibilidade(tost_todos, tost_sem):
    """Quantas conclusões mudam ao excluir execuções atípicas."""
    chave = ["endpoint", "metrica", "contraste"]
    m = tost_todos[chave + ["conclusao"]].merge(tost_sem[chave + ["conclusao"]], on=chave,
                                                 suffixes=("_todos", "_sem"))
    return m[m.metrica.isin(METRICAS_DESEMPENHO)]


def deriva(df, metrica, endpoint="geral"):
    """Correlação de Spearman entre a ordem de execução e a métrica (deriva temporal da máquina)."""
    base = df[df.endpoint.eq(endpoint)]
    r = stats.spearmanr(base.ordem, base[metrica])
    return float(r.statistic), float(r.pvalue)


def interacao(df, metrica, endpoint="geral", confianca=0.95):
    """Média e IC t de cada célula do fatorial 2×2."""
    base = df[df.endpoint.eq(endpoint)]
    linhas = []
    for (versao, mitigacao), grupo in base.groupby(["php_version", "mitigacao"]):
        v = grupo[metrica].dropna()
        semi = stats.t.ppf((1 + confianca) / 2, len(v) - 1) * v.std() / np.sqrt(len(v)) if len(v) > 1 else np.nan
        linhas.append(dict(php_version=versao, mitigacao=mitigacao, n=len(v), media=v.mean(),
                           ic_inf=v.mean() - semi, ic_sup=v.mean() + semi))
    return pd.DataFrame(linhas)


def perfil_relativo(df, metricas=METRICAS_DESEMPENHO, endpoint="geral", referencia="T1"):
    """Mediana de cada tratamento em % da mediana do tratamento de referência."""
    base = df[df.endpoint.eq(endpoint)]
    med = base.groupby("tratamento")[list(metricas)].median()
    return (med / med.loc[referencia] - 1) * 100


def ler_fases_k6(pasta):
    """Tempo médio de cada fase HTTP do k6 por execução (lido dos JSON brutos)."""
    linhas = []
    for arquivo in sorted(Path(pasta).glob("*.json")):
        try:
            bruto = json.loads(arquivo.read_text(encoding="utf-8"))["metricas_brutas_k6"]
        except (OSError, ValueError, KeyError):
            continue
        linha = {"execucao_id": arquivo.stem}
        for chave, nome in FASES_K6.items():
            linha[nome] = bruto.get(chave, {}).get("values", {}).get("avg", np.nan)
        duracao = bruto.get("http_req_duration", {}).get("values", {})
        linha.update(latencia_media_ms=duracao.get("avg", np.nan), latencia_max_ms=duracao.get("max", np.nan),
                     kb_por_requisicao=bruto.get("data_received", {}).get("values", {}).get("count", np.nan)
                     / max(bruto.get("http_reqs", {}).get("values", {}).get("count", 1), 1) / 1024,
                     vus_pico=bruto.get("vus", {}).get("values", {}).get("max", np.nan))
        linhas.append(linha)
    return pd.DataFrame(linhas)


def custo_capacidade(servidores, variacao_rps_pct):
    """Servidores extras para manter a mesma vazão se cada um perder `variacao_rps_pct` % de vazão."""
    if variacao_rps_pct >= 0:
        return 0.0
    fator = 1 / (1 + variacao_rps_pct / 100)
    return servidores * fator - servidores


def janela_cobertura(rq3):
    """Dias entre a 1ª e a última correção publicada por distribuidor (só quem tem data)."""
    d = rq3[rq3.incluir_analise.eq("sim") & rq3.evento.eq(1)].copy()
    d["janela_dias"] = d.dias_ate_ultima_correcao - d.dias_ate_primeira_correcao
    return d.sort_values(["dias_ate_ultima_correcao", "dias_ate_primeira_correcao"])
