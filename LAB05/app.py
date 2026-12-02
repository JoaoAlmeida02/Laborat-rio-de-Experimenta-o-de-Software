"""Dashboard do LAB05: corrigir o PHP2Shell custa desempenho?

Página única narrativa: cada seção é uma pergunta, um gráfico interativo e a resposta em uma linha.
Execute a partir de LAB05: python -m streamlit run app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from scripts.analise_rq1_rq2 import assinatura, detectar_entrada, preparar
from scripts.painel import (METRICAS_DESEMPENHO, custo_capacidade, equivalencia, execucoes_atipicas,
                            interacao, janela_cobertura, ler_fases_k6)

RAIZ = Path(__file__).resolve().parent
DADOS = RAIZ / "dados"
RESULTADOS = RAIZ / "resultados"

# Paleta Okabe-Ito (segura para daltônicos).
AZUL, LARANJA, VERDE, CEU, VERMELHO, ROSA = "#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7"
CINZA, TINTA, SUAVE = "#B8BCC6", "#1D2433", "#6B7280"
COR_VERSAO = {"8.4.26 (vulnerável)": VERMELHO, "8.4.27 (corrigido)": VERDE}
COR_MITIGACAO = {"Desligada": LARANJA, "Ligada": AZUL}
COR_TRATAMENTO = {"T1": VERMELHO, "T2": LARANJA, "T3": VERDE, "T4": AZUL}
COR_CONCLUSAO = {"equivalente": VERDE, "inconclusivo": CINZA, "não equivalente": VERMELHO}
COR_GRUPO = {"Distribuição Linux comercial": AZUL, "Distribuição Linux comunitária": CEU,
             "Nuvem": LARANJA, "Hospedagem": VERDE}
NOME_GRUPO = {"comercial": "Distribuição Linux comercial", "comunitario": "Distribuição Linux comunitária",
              "nuvem": "Nuvem", "hospedagem": "Hospedagem"}
NOME_METRICA = {"rps": "Vazão (req/s)", "p50_ms": "Latência p50 (ms)", "p95_ms": "Latência p95 (ms)",
                "p99_ms": "Latência p99 (ms)", "mem_php_media_mb": "Memória média (MB)",
                "mem_php_pico_mb": "Pico de memória (MB)"}
CURTO = {"rps": "Vazão", "p50_ms": "p50", "p95_ms": "p95", "p99_ms": "p99",
         "mem_php_media_mb": "Mem. média", "mem_php_pico_mb": "Mem. pico"}
NOME_ENDPOINT = {"geral": "Todos os endpoints", "home": "Página inicial", "rest_posts": "API REST",
                 "sessao_upload": "Sessão e upload"}
TRATAMENTOS = pd.DataFrame({
    "Tratamento": ["T1", "T2", "T3", "T4"],
    "PHP": ["8.4.26 (vulnerável)", "8.4.26 (vulnerável)", "8.4.27 (corrigido)", "8.4.27 (corrigido)"],
    "Mitigação": ["Desligada", "Ligada", "Desligada", "Ligada"],
    "session.upload_progress.enabled": ["1 (padrão)", "0 (mitigação)", "1 (padrão)", "0 (mitigação)"],
})
FONTE = "Inter, 'Segoe UI', system-ui, sans-serif"

CSS = f"""
<style>
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], header [data-testid="stToolbar"] {{display:none}}
.block-container {{max-width: 1120px; padding-top: 2.2rem; padding-bottom: 5rem}}
html, body, [class*="css"] {{font-family: {FONTE}}}
.topo {{border-bottom: 1px solid #D9DCE3; padding-bottom: 1.4rem; margin-bottom: 1.2rem}}
.topo small {{color: {SUAVE}; font-size: .85rem}}
.topo h1 {{font-size: 2.1rem; line-height: 1.2; margin: .25rem 0 1.2rem; padding: 0; color: {TINTA}; font-weight: 700}}
.kpis {{display: grid; grid-template-columns: repeat(4, 1fr)}}
.kpi {{padding: 0 18px; border-left: 1px solid #D9DCE3}}
.kpi:first-child {{padding-left: 0; border-left: 0}}
.kpi b {{display: block; font-size: 1.7rem; font-weight: 700; color: {TINTA}; line-height: 1.15}}
.kpi span {{font-size: .85rem; color: {SUAVE}}}
.secao {{display: flex; align-items: baseline; gap: 14px; margin: 3.4rem 0 .2rem}}
.secao .n {{flex: none; width: 34px; height: 34px; border-radius: 50%; background: {TINTA}; color: white;
            display: grid; place-items: center; font-weight: 700; font-size: .95rem}}
.secao h2 {{margin: 0; padding: 0; font-size: 1.65rem; font-weight: 750; color: {TINTA}}}
.resposta {{border-left: 5px solid var(--cor); background: color-mix(in srgb, var(--cor) 9%, white);
            padding: .85rem 1.1rem; border-radius: 0 12px 12px 0; font-size: 1.08rem; color: {TINTA};
            margin: .6rem 0 1rem}}
.resposta b {{color: var(--cor)}}
.chip {{display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: .8rem; font-weight: 600;
        background: #EEF1F6; color: {SUAVE}; margin-right: 6px}}
.acao {{border: 1px solid #E5E7EB; border-radius: 16px; padding: 1.1rem 1.2rem; height: 100%; background: white}}
.acao .i {{font-size: 1.6rem}} .acao b {{display: block; margin: .3rem 0 .2rem; color: {TINTA}}}
.acao span {{color: {SUAVE}; font-size: .92rem}}
div[data-testid="stPlotlyChart"] {{border: 1px solid #ECEEF2; border-radius: 16px; padding: 6px 4px; background: white}}
</style>
"""


# ---------------------------------------------------------------- utilidades (também usadas nos testes)

@st.cache_data
def ler_csv(caminho, versao=None):
    return pd.read_csv(caminho) if Path(caminho).is_file() else None


def carregar_csv(caminho):
    try:
        return ler_csv(caminho, caminho.stat().st_mtime_ns)
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as erro:
        st.warning(f"Não foi possível ler {caminho.name}: {erro}")
        return None


def filtrar(df, filtros):
    if df is None:
        return None
    for coluna, selecao in filtros.items():
        if coluna in df:
            df = df[df[coluna].isin(selecao)]
    return df


def filtrar_inferencia(a, e, tratamentos):
    # As tabelas preservam a família original de Holm e ocultam contrastes sem suas células.
    selecionados = set(tratamentos)
    contrastes = [nome for nome, exige in {"T1 vs T3": {"T1", "T3"}, "T1 vs T2": {"T1", "T2"},
                                           "versao": {"T1", "T2", "T3", "T4"},
                                           "mitigacao": {"T1", "T2", "T3", "T4"}}.items()
                  if exige <= selecionados]
    return (a if {"T1", "T2", "T3", "T4"} <= selecionados else filtrar(a, {"efeito": []}),
            filtrar(e, {"contraste": contrastes}))


def pct(valor, casas=1):
    return f"{valor:+.{casas}f}".replace(".", ",") + "%"


def numero(valor, casas=0):
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def secao(n, titulo):
    st.markdown(f'<div class="secao"><div class="n">{n}</div><h2>{titulo}</h2></div>', unsafe_allow_html=True)


def resposta(texto, cor=VERDE):
    st.markdown(f'<div class="resposta" style="--cor:{cor}">{texto}</div>', unsafe_allow_html=True)


def grafico(fig, chave, altura=420, **kwargs):
    fig.update_layout(template="plotly_white", height=altura, font=dict(family=FONTE, size=13, color=TINTA),
                      title=dict(font=dict(size=15), x=0.01), margin=dict(l=16, r=16, t=52, b=16),
                      legend=dict(orientation="h", y=-0.14, yanchor="top", x=0, xanchor="left", title=None),
                      hoverlabel=dict(font_family=FONTE, bgcolor="white"), plot_bgcolor="white",
                      paper_bgcolor="white")
    fig.update_xaxes(gridcolor="#F0F2F5", zeroline=False)
    fig.update_yaxes(gridcolor="#F0F2F5", zeroline=False)
    return st.plotly_chart(fig, width="stretch", key=chave, theme=None,
                           config={"displaylogo": False}, **kwargs)


# ---------------------------------------------------------------- dados

def preparar_desempenho():
    entrada = detectar_entrada(DADOS)
    bruto = carregar_csv(entrada)
    if bruto is None:
        return None, None
    try:
        df, _ = preparar(bruto)
    except ValueError as erro:
        st.error(str(erro))
        return None, None
    df = df.assign(
        Versão=df.php_version.map({"8.4.26": "8.4.26 (vulnerável)", "8.4.27": "8.4.27 (corrigido)"}),
        Mitigação=df.mitigacao.map({0: "Desligada", 1: "Ligada"}),
    )
    return df, assinatura(entrada)


@st.cache_data(show_spinner="Recalculando a análise…")
def equivalencia_cache(_df, origem, margem, alfa, excluir):
    return equivalencia(_df, margem=margem, alfa=alfa, excluir=excluir)


@st.cache_data
def fases_cache(pasta, versao):
    return ler_fases_k6(pasta)


def linha_tost(tost, metrica, contraste, endpoint="geral"):
    r = tost[(tost.endpoint == endpoint) & (tost.metrica == metrica) & (tost.contraste == contraste)]
    return r.iloc[0] if not r.empty else None


# ---------------------------------------------------------------- blocos da página

def hero(tost, rq3, impacto):
    perf = tost[tost.metrica.isin(METRICAS_DESEMPENHO)]
    prejuizos = int(perf.conclusao.eq("não equivalente").sum())
    p95 = linha_tost(tost, "p95_ms", "versao")
    d = rq3[rq3.incluir_analise.eq("sim")] if rq3 is not None else None
    dia0 = f"{int((d.evento.eq(1) & d.tempo_dias.eq(0)).sum())}/{len(d)}" if d is not None else "—"
    eol = impacto[impacto.indicador.str.startswith("Sites PHP em ramos sem")] if impacto is not None else None
    eol = f"{numero(eol.valor.iloc[0], 1)}%" if eol is not None and not eol.empty else "—"
    kpis = [(str(prejuizos), f"prejuízos de desempenho em {len(perf)} testes"),
            (pct(p95.diferenca_pct) if p95 is not None else "—", "na latência p95 com a correção"),
            (dia0, "distribuidores corrigiram no dia 0"),
            (eol, "dos sites PHP em ramos sem correção")]
    cards = "".join(f'<div class="kpi"><b>{v}</b><span>{t}</span></div>' for v, t in kpis)
    st.markdown(f"""<div class="topo"><small>LAB05 · CVE-2026-109618 e 109619 · 96 execuções · 14 distribuidores</small>
        <h1>Corrigir o PHP2Shell deixa o site mais lento?</h1>
        <div class="kpis">{cards}</div></div>""", unsafe_allow_html=True)


def bloco_correcao(df, tost, metrica, endpoint, margem):
    secao(1, "A correção deixa o WordPress mais lento?")
    base = df[df.endpoint.eq(endpoint)]
    r = linha_tost(tost, metrica, "versao", endpoint)
    if r is not None:
        cor = COR_CONCLUSAO[r.conclusao] if r.conclusao != "inconclusivo" else LARANJA
        veredito = {"equivalente": "Não.", "não equivalente": "Sim."}.get(r.conclusao, "Não dá para provar que não.")
        resposta(f"<b>{veredito}</b> {NOME_METRICA[metrica]}: {pct(r.diferenca_pct)} "
                 f"(IC 90% {pct(r.ic_inf_pct)} a {pct(r.ic_sup_pct)}) · margem ±{margem * 100:.0f}%", cor)
    fig = px.violin(base, x="Versão", y=metrica, color="Versão", color_discrete_map=COR_VERSAO, box=True,
                    points="all", category_orders={"Versão": list(COR_VERSAO)},
                    hover_data=["execucao_id", "tratamento"], labels={metrica: NOME_METRICA[metrica]},
                    title=f"{NOME_METRICA[metrica]} em cada execução · {NOME_ENDPOINT[endpoint]}")
    fig.update_traces(meanline_visible=True, jitter=0.35, pointpos=-1.7, spanmode="hard",
                      marker=dict(size=6, opacity=0.7))
    fig.update_layout(showlegend=False, xaxis_title=None)
    q02, q98 = base[metrica].quantile([0.02, 0.98])
    folga = (q98 - q02) * 0.6
    if ((base[metrica] < q02 - folga) | (base[metrica] > q98 + folga)).any():
        fig.update_yaxes(range=[q02 - folga, base[metrica].max() + folga * 0.3])
    grafico(fig, "violino", 500)


def bloco_mitigacao(df, tost, metrica, endpoint, margem):
    secao(2, "E desligar o upload_progress (a mitigação)?")
    r = linha_tost(tost, metrica, "mitigacao", endpoint)
    if r is not None:
        cor = COR_CONCLUSAO[r.conclusao] if r.conclusao != "inconclusivo" else LARANJA
        veredito = {"equivalente": "Também não pesa.", "não equivalente": "Pesa."}.get(r.conclusao,
                                                                                    "Sem diferença provada.")
        resposta(f"<b>{veredito}</b> {pct(r.diferenca_pct)} (IC 90% {pct(r.ic_inf_pct)} a {pct(r.ic_sup_pct)}). "
                 "As linhas quase paralelas mostram que correção e mitigação não interagem.", cor)
    i = interacao(df, metrica, endpoint)
    i["Versão"] = i.php_version.map({"8.4.26": "8.4.26<br>vulnerável", "8.4.27": "8.4.27<br>corrigido"})
    fig = go.Figure()
    for mit, cor in COR_MITIGACAO.items():
        s = i[i.mitigacao.eq(1 if mit == "Ligada" else 0)].sort_values("php_version")
        fig.add_trace(go.Scatter(
            x=s["Versão"], y=s.media, name=f"Mitigação {mit.lower()}", mode="lines+markers+text",
            text=[numero(v, 1) for v in s.media], textposition="middle right" if mit == "Ligada" else "middle left",
            line=dict(color=cor, width=3), marker=dict(size=14, line=dict(width=2, color="white")),
            error_y=dict(type="data", symmetric=False, array=s.ic_sup - s.media, arrayminus=s.media - s.ic_inf,
                         thickness=1.5, width=6, color=cor),
            customdata=np.c_[s.ic_inf, s.ic_sup], cliponaxis=False,
            hovertemplate="%{x}<br>média %{y:.2f}<br>IC 95% %{customdata[0]:.2f} a %{customdata[1]:.2f}"
                          f"<extra>{mit}</extra>"))
    fig.update_layout(title=f"Média de {NOME_METRICA[metrica]} nas 4 combinações (barras = IC 95%)",
                      xaxis=dict(title=None, range=[-0.4, 1.4]), yaxis_title=None)
    grafico(fig, "interacao", 420)


def bloco_mapa(tost, margem):
    secao(3, "E nas outras métricas e endpoints?")
    perf = tost[tost.metrica.isin(METRICAS_DESEMPENHO)]
    eq = int(perf.conclusao.eq("equivalente").sum())
    resposta(f"<b>{eq} de {len(perf)}</b> comparações são equivalentes dentro de ±{margem * 100:.0f}% e "
             f"<b>nenhuma</b> mostra prejuízo. Cinza = faltou precisão.", VERDE if eq > len(perf) / 2 else LARANJA)
    escolha = st.segmented_control("Comparação", ["versao", "mitigacao"], default="versao", key="mapa_contraste",
                                   format_func={"versao": "Correção", "mitigacao": "Mitigação"}.get) or "versao"
    t = perf[perf.contraste.eq(escolha)]
    z, txt, hov = [], [], []
    for ep in NOME_ENDPOINT:
        zl, tl, hl = [], [], []
        for m in METRICAS_DESEMPENHO:
            r = t[(t.endpoint == ep) & (t.metrica == m)]
            if r.empty:
                zl.append(None); tl.append(""); hl.append("")
                continue
            r = r.iloc[0]
            zl.append({"equivalente": 0, "inconclusivo": 1, "não equivalente": 2}[r.conclusao])
            tl.append(pct(r.diferenca_pct))
            hl.append(f"{r.conclusao}<br>IC 90% {pct(r.ic_inf_pct)} a {pct(r.ic_sup_pct)}<br>p Holm {r.p_holm:.3g}")
        z.append(zl); txt.append(tl); hov.append(hl)
    escala = [[0, VERDE], [.333, VERDE], [.334, CINZA], [.666, CINZA], [.667, VERMELHO], [1, VERMELHO]]
    fig = go.Figure(go.Heatmap(z=z, x=[CURTO[m] for m in METRICAS_DESEMPENHO], y=list(NOME_ENDPOINT.values()),
                               zmin=0, zmax=2, colorscale=escala, showscale=False, xgap=4, ygap=4, text=txt,
                               texttemplate="%{text}", textfont=dict(size=15, color="white"), customdata=hov,
                               hovertemplate="<b>%{y} · %{x}</b><br>%{customdata}<extra></extra>"))
    fig.update_layout(title="Diferença estimada em cada célula · verde equivalente, cinza inconclusivo",
                      yaxis=dict(autorange="reversed"), xaxis=dict(side="bottom"))
    grafico(fig, "mapa", 340)


def bloco_atipica(df_todos, tost_todos, tost_sem, extremas):
    secao(4, "Por que tantos cinzas?")
    perf = lambda t: t[t.metrica.isin(METRICAS_DESEMPENHO)].conclusao.value_counts()
    com, sem = perf(tost_todos), perf(tost_sem)
    resposta(f"<b>Uma execução só.</b> {' '.join(f'<code>{e}</code>' for e in extremas)} rodou bem acima das outras. "
             f"Sem ela, os equivalentes vão de <b>{com.get('equivalente', 0)}</b> para "
             f"<b>{sem.get('equivalente', 0)}</b>.", LARANJA)
    c1, c2 = st.columns([3, 2])
    g = df_todos[df_todos.endpoint.eq("geral")].assign(
        Execução=lambda x: np.where(x.execucao_id.isin(extremas), "Atípica", "Normal"))
    with c1:
        fig = px.scatter(g, x="rps", y="p95_ms", color="tratamento",
                         color_discrete_map=COR_TRATAMENTO,
                         category_orders={"tratamento": list(COR_TRATAMENTO)}, custom_data=["execucao_id"],
                         hover_data={"execucao_id": True, "ordem": True},
                         labels={"rps": "Vazão (req/s)", "p95_ms": "Latência p95 (ms)"},
                         title="Cada ponto é uma execução (laço para selecionar)")
        fig.update_traces(marker=dict(size=10, line=dict(width=1, color="white")))
        at_ = g[g.execucao_id.isin(extremas)]
        fig.add_trace(go.Scatter(x=at_.rps, y=at_.p95_ms, mode="markers", showlegend=False, hoverinfo="skip",
                                 marker=dict(size=24, symbol="circle-open", color=VERMELHO, line=dict(width=2.5))))
        for e in extremas:
            p = g[g.execucao_id.eq(e)].iloc[0]
            fig.add_annotation(x=p.rps, y=p.p95_ms, text=e, ax=-60, ay=-40, font=dict(color=VERMELHO))
        fig.update_layout(dragmode="lasso")
        ev = grafico(fig, "atipica", 420, on_select="rerun", selection_mode=("points", "box", "lasso"))
    with c2:
        dados = pd.DataFrame({"Análise": ["Com todas", "Sem a atípica"] * 3,
                              "Conclusão": ["equivalente"] * 2 + ["inconclusivo"] * 2 + ["não equivalente"] * 2,
                              "Testes": [com.get("equivalente", 0), sem.get("equivalente", 0),
                                         com.get("inconclusivo", 0), sem.get("inconclusivo", 0),
                                         com.get("não equivalente", 0), sem.get("não equivalente", 0)]})
        fig = px.bar(dados, x="Análise", y="Testes", color="Conclusão", color_discrete_map=COR_CONCLUSAO,
                     text="Testes", title="Conclusões dos 96 testes")
        fig.update_traces(marker_line_width=2, marker_line_color="white", textfont_color="white")
        fig.update_layout(xaxis_title=None, yaxis_title=None, bargap=.35)
        grafico(fig, "sens", 420)
    pontos = [p["customdata"][0] for p in (ev.selection.points if ev else []) if p.get("customdata")]
    if pontos:
        st.dataframe(g[g.execucao_id.isin(pontos)][["execucao_id", "tratamento", "ordem", "rps", "p50_ms", "p95_ms",
                                                   "p99_ms", "mem_php_pico_mb"]], hide_index=True, width="stretch")


def bloco_tempo(df_todos, excluir):
    secao(5, "Onde vai o tempo de cada requisição?")
    pasta = DADOS / "brutos" / "brutos_k6"
    if not pasta.is_dir():
        st.info("JSON brutos do k6 indisponíveis.")
        return
    fases = fases_cache(str(pasta), max((f.stat().st_mtime_ns for f in pasta.glob("*.json")), default=0))
    fases = fases.merge(df_todos[df_todos.endpoint.eq("geral")][["execucao_id", "tratamento"]], on="execucao_id")
    fases = fases[~fases.execucao_id.isin(excluir)]
    share = (fases["Processamento no servidor (TTFB)"] / fases.latencia_media_ms * 100).mean()
    resposta(f"<b>{numero(share, 1)}% é o PHP processando.</b> É exatamente onde a correção atuaria, e mesmo assim "
             "as barras dos quatro tratamentos são iguais.", AZUL)
    nomes = {"Processamento no servidor (TTFB)": AZUL, "Recebimento": CEU, "Envio": LARANJA,
             "Espera de conexão": CINZA}
    media = fases.groupby("tratamento")[list(nomes)].mean().reset_index().melt(
        id_vars="tratamento", var_name="Fase", value_name="ms")
    rot = {"T1": "T1 · vulnerável", "T2": "T2 · vulnerável + mitigação", "T3": "T3 · corrigido",
           "T4": "T4 · corrigido + mitigação"}
    media["Tratamento"] = media.tratamento.map(rot)
    fig = px.bar(media, x="ms", y="Tratamento", color="Fase", orientation="h", color_discrete_map=nomes,
                 category_orders={"Tratamento": list(rot.values())}, labels={"ms": "ms por requisição"},
                 title="Tempo médio por fase HTTP (k6)")
    fig.update_traces(marker_line_width=2, marker_line_color="white",
                      hovertemplate="%{y}<br>%{fullData.name}: %{x:.1f} ms<extra></extra>")
    fig.update_layout(yaxis_title=None, xaxis_title=None, xaxis_ticksuffix=" ms", bargap=.35)
    grafico(fig, "fases", 320)


def bloco_rq3(raw):
    secao(6, "Quando a correção chegou a quem usa?")
    if raw is None or "incluir_analise" not in raw:
        st.info("Dados da RQ3 indisponíveis.")
        return
    d = raw[raw.incluir_analise.eq("sim")]
    dia0 = int((d.evento.eq(1) & d.tempo_dias.eq(0)).sum())
    resposta(f"<b>No mesmo dia para {dia0} de {len(d)}.</b> A nuvem gerenciada ficou para trás "
             "(AWS em até 9 dias, Azure sem boletim até 24/11).", VERDE)
    c1, c2 = st.columns(2)
    km = carregar_csv(RESULTADOS / "rq3_km_tabela.csv")
    with c1:
        if km is not None:
            k = km[km.analise.eq("Principal")]
            cores = {"Geral": TINTA, "Distribuição Linux": AZUL, "Hospedagem": VERDE, "Nuvem": LARANJA}
            fig = go.Figure()
            for grupo, s in k.groupby("grupo", sort=False):
                s = s.sort_values("tempo_dias")
                t = np.r_[0, s.tempo_dias, 35]
                y = np.r_[1, s.sem_correcao] * 100
                fig.add_trace(go.Scatter(x=np.repeat(t, 2)[1:-1], y=np.repeat(y, 2), mode="lines",
                                         name=f"{grupo} ({int(s.n.iloc[0])})",
                                         line=dict(color=cores.get(grupo, ROSA), width=3 if grupo == "Geral" else 2.2,
                                                   dash="dot" if grupo == "Geral" else "solid"),
                                         hovertemplate="dia %{x}: %{y:.0f}% sem correção<extra>" + grupo + "</extra>"))
            fig.update_layout(title="% ainda sem correção (Kaplan–Meier)", xaxis_title="Dias desde 21/10/2026",
                              yaxis=dict(range=[0, 104], ticksuffix="%", title=None), hovermode="x unified")
            grafico(fig, "km", 420)
    with c2:
        j = janela_cobertura(raw).assign(Grupo=lambda x: x.grupo.map(NOME_GRUPO))
        fig = go.Figure()
        for r in j.itertuples():
            fig.add_trace(go.Scatter(x=[r.dias_ate_primeira_correcao, r.dias_ate_ultima_correcao],
                                     y=[r.distribuidor] * 2, mode="lines", showlegend=False, hoverinfo="skip",
                                     line=dict(color=COR_GRUPO[r.Grupo], width=4)))
        for grupo, s in j.groupby("Grupo"):
            fig.add_trace(go.Scatter(x=s.dias_ate_ultima_correcao, y=s.distribuidor, mode="markers", name=grupo,
                                     marker=dict(size=11, color=COR_GRUPO[grupo], line=dict(width=1.5, color="white")),
                                     customdata=np.c_[s.dias_ate_primeira_correcao, s.n_avisos],
                                     hovertemplate="<b>%{y}</b><br>1º produto: dia %{customdata[0]:.0f}<br>último: dia "
                                                   "%{x:.0f}<br>%{customdata[1]:.0f} avisos<extra></extra>"))
        pend = d[d.evento.eq(0)]
        fig.add_trace(go.Scatter(x=pend.tempo_dias, y=pend.distribuidor, mode="markers", name="Sem correção",
                                 marker=dict(size=13, symbol="x", color=VERMELHO),
                                 hovertemplate="<b>%{y}</b><br>sem correção após %{x} dias<extra></extra>"))
        fig.update_layout(title="Do 1º ao último produto corrigido", xaxis_title="Dias desde 21/10/2026",
                          yaxis=dict(title=None, tickfont=dict(size=11)), showlegend=False)
        grafico(fig, "janela", 420)


def bloco_risco(impacto):
    secao(7, "Então quem está em risco?")
    resposta("<b>Quem roda ramo sem suporte.</b> 7.4, 8.0 e 8.1 não recebem a correção oficial: "
             "o custo ali é migrar, não desempenho.", VERMELHO)
    c1, c2 = st.columns([3, 2])
    ev = carregar_csv(DADOS / "evidencias_php.csv")
    with c1:
        if ev is not None:
            ev = ev.assign(Ramo="PHP " + ev.ramo.astype(str), Situação=np.where(
                ev.recebeu_correcao_php2shell.eq("sim"), "Recebeu a correção", "Sem correção (fim de vida)"))
            fig = px.timeline(ev, x_start="lancamento_ramo", x_end="fim_suporte_seguranca", y="Ramo",
                              color="Situação", color_discrete_map={"Recebeu a correção": VERDE,
                                                                     "Sem correção (fim de vida)": VERMELHO},
                              hover_data={"ultima_versao": True}, title="Vida útil de cada ramo do PHP")
            fig.add_vline(x=pd.Timestamp("2026-10-21").timestamp() * 1000, line_dash="dash", line_color=TINTA)
            fig.add_annotation(x=pd.Timestamp("2026-10-21"), y=1, yref="paper", text="PHP2Shell", showarrow=False,
                               yanchor="bottom", font=dict(size=12))
            fig.update_yaxes(categoryorder="category descending", title=None)
            grafico(fig, "ramos", 380)
    with c2:
        v = dict(zip(impacto.indicador, impacto.valor)) if impacto is not None else {}
        sem = v.get("Sites (com linguagem conhecida) em PHP sem correção oficial", 30.4)
        fig = go.Figure(go.Funnel(y=["Todos os sites", "Usam PHP", "PHP sem correção"], x=[100, 68.1, sem],
                                  texttemplate="%{x:.1f}%", marker=dict(color=[CINZA, AZUL, VERMELHO]),
                                  connector=dict(fillcolor="#F3F4F6"),
                                  hovertemplate="%{y}: %{x:.1f}% dos sites<extra></extra>"))
        fig.update_layout(title="Exposição na web (W3Techs)")
        grafico(fig, "funil", 380)


def bloco_acao(tost):
    secao(8, "O que fazer")
    acoes = [("🔄", "Atualize já", "8.4.27 ou o patch do seu ramo, sem reservar capacidade extra."),
             ("🛡️", "Não dá agora?", "Desligue session.upload_progress.enabled. Custo zero."),
             ("🚚", "Ramo antigo?", "Migre ou use backport (cPanel, Plesk, Red Hat).")]
    for col, (i, t, d) in zip(st.columns(3), acoes):
        col.markdown(f'<div class="acao"><div class="i">{i}</div><b>{t}</b><span>{d}</span></div>',
                     unsafe_allow_html=True)
    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        c = st.columns([1, 1, 1, 1])
        servidores = c[0].number_input("🧮 Seus servidores PHP", 1, 100_000, 100, 10)
        r = linha_tost(tost, "rps", "versao")
        est, pior = (r.diferenca_pct, min(r.ic_inf_pct, 0)) if r is not None else (0, 0)
        c[1].metric("Vazão com a correção", pct(est))
        c[2].metric("Servidores extras", numero(np.ceil(custo_capacidade(servidores, est))))
        c[3].metric("No pior caso (IC 90%)", numero(np.ceil(custo_capacidade(servidores, pior))))


def rodape(tost, anova, rq3):
    st.markdown("<div style='height:3rem'></div>", unsafe_allow_html=True)
    with st.expander("Como foi feito"):
        st.dataframe(TRATAMENTOS, hide_index=True, width="stretch")
        st.markdown("Fatorial 2×2 · 24 repetições por tratamento · ordem aleatória (semente 42) · 30 s de aquecimento "
                    "+ 60 s de medição · 10 usuários virtuais (k6) · TOST com IC 90% e Holm · Kaplan–Meier para a RQ3.")
    with st.expander("Tabelas estatísticas"):
        st.dataframe(tost[tost.metrica.isin(METRICAS_DESEMPENHO)][
            ["endpoint", "metrica", "contraste", "diferenca_pct", "ic_inf_pct", "ic_sup_pct", "p_holm", "conclusao"]]
            .round(3), hide_index=True, width="stretch")
        st.dataframe(anova[["endpoint", "metrica", "efeito", "teste", "f", "p_holm", "eta2_parcial", "magnitude"]]
                     .round(4), hide_index=True, width="stretch")
        lr = carregar_csv(RESULTADOS / "rq3_logrank.csv")
        if lr is not None:
            st.dataframe(lr, hide_index=True, width="stretch")
    with st.expander("Limitações"):
        st.markdown("- Uma máquina, um WordPress, um ramo (8.4).\n"
                    "- Carga sintética de 10 usuários; o k6 é um gerador fechado.\n"
                    "- Uma execução atípica domina a variância de T1; a análise oficial a mantém.\n"
                    "- RQ3 com 14 distribuidores: log-rank de baixo poder; data do boletim ≠ data de instalação.\n"
                    "- W3Techs só vê sites que expõem a versão do PHP.\n"
                    "- Nenhum exploit foi escrito ou executado.")


# ---------------------------------------------------------------- app

def main():
    st.set_page_config(page_title="LAB05 · PHP2Shell", page_icon="🛡️", layout="wide",
                       initial_sidebar_state="collapsed")
    st.markdown(CSS, unsafe_allow_html=True)
    df, origem = preparar_desempenho()
    rq3 = carregar_csv(DADOS / "rq3_correcoes.csv")
    impacto = carregar_csv(RESULTADOS / "impacto.csv")
    if df is None:
        st.warning("Execute `python scripts/reproduzir.py` para gerar os dados de desempenho.")
        return
    placeholder_hero = st.empty()
    endpoint, metrica, margem, alfa, excluir = "geral", "p95_ms", 0.05, 0.05, []
    extremas = sorted(execucoes_atipicas(df, 10).execucao_id.unique())
    anova, tost = equivalencia_cache(df, origem, margem, alfa, tuple(excluir))
    _, tost_todos = equivalencia_cache(df, origem, margem, alfa, ())
    _, tost_sem = equivalencia_cache(df, origem, margem, alfa, tuple(extremas))
    with placeholder_hero.container():
        hero(tost, rq3, impacto)
    base = df[~df.execucao_id.isin(excluir)]

    bloco_correcao(base, tost, metrica, endpoint, margem)
    bloco_mitigacao(base, tost, metrica, endpoint, margem)
    bloco_mapa(tost, margem)
    bloco_atipica(df, tost_todos, tost_sem, extremas)
    bloco_tempo(df, excluir)
    bloco_rq3(rq3)
    bloco_risco(impacto)
    bloco_acao(tost)
    rodape(tost, anova, rq3)


if __name__ == "__main__":
    main()
