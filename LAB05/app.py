"""Dashboard do LAB05: custo da correção do PHP2Shell e tempo até a correção.

Execute: python -m streamlit run app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from scripts.analise_rq1_rq2 import METRICAS, assinatura, detectar_entrada, preparar

RAIZ = Path(__file__).resolve().parent
DADOS = RAIZ / "dados"
RESULTADOS = RAIZ / "resultados"

# Paleta Okabe-Ito: distinguível por daltônicos.
AZUL, LARANJA, VERDE, ROSA, CEU, VERMELHO = "#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00"
COR_VERSAO = {"8.4.26 (vulnerável)": VERMELHO, "8.4.27 (corrigido)": VERDE}
COR_MITIGACAO = {"Desligada": LARANJA, "Ligada": AZUL}
COR_GRUPO = {"Distribuição Linux comercial": AZUL, "Distribuição Linux comunitária": CEU,
             "Nuvem": LARANJA, "Hospedagem": VERDE}
NOME_GRUPO = {"comercial": "Distribuição Linux comercial", "comunitario": "Distribuição Linux comunitária",
              "nuvem": "Nuvem", "hospedagem": "Hospedagem"}
NOME_METRICA = {
    "rps": "Vazão (req/s)", "p50_ms": "Latência p50 (ms)", "p95_ms": "Latência p95 (ms)",
    "p99_ms": "Latência p99 (ms)", "mem_php_media_mb": "Memória média do PHP-FPM (MB)",
    "mem_php_pico_mb": "Pico de memória do PHP-FPM (MB)",
}
NOME_ENDPOINT = {"geral": "Geral (todos os endpoints)", "home": "Página inicial",
                 "rest_posts": "API REST de posts", "sessao_upload": "Sessão e upload"}
TRATAMENTOS = pd.DataFrame({
    "Tratamento": ["T1", "T2", "T3", "T4"],
    "PHP": ["8.4.26 (vulnerável)", "8.4.26 (vulnerável)", "8.4.27 (corrigido)", "8.4.27 (corrigido)"],
    "Mitigação": ["Desligada", "Ligada", "Desligada", "Ligada"],
    "session.upload_progress.enabled": ["1 (padrão)", "0 (mitigação)", "1 (padrão)", "0 (mitigação)"],
})
LAYOUT = dict(template="plotly_white", font=dict(size=15), margin=dict(l=20, r=20, t=70, b=40),
              legend=dict(orientation="h", y=-0.15))


# ---------------------------------------------------------------- dados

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


def fonte_desempenho(tabela_resultado, origem):
    if tabela_resultado is None or "origem" not in tabela_resultado or origem is None:
        return None
    tabela_resultado = tabela_resultado[tabela_resultado.origem.eq(origem)]
    if tabela_resultado.empty:
        return None
    return tabela_resultado.drop(columns=["origem", "avisos"], errors="ignore")


def mostrar(fig, chave, altura=520):
    fig.update_layout(**LAYOUT, height=altura)
    st.plotly_chart(fig, width="stretch", key=chave)


def pct(valor):
    return f"{valor:+.1f}".replace(".", ",") + "%"


def numero(valor, casas=0):
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ---------------------------------------------------------------- RQ1 / RQ2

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


def frase_veredito(linha):
    """Texto simples sobre o efeito, em % e com a faixa de incerteza."""
    p = linha.diferenca / linha.referencia * 100
    lo, hi = linha.ic90_inferior / linha.referencia * 100, linha.ic90_superior / linha.referencia * 100
    faixa = f"intervalo de 90%: {pct(lo)} a {pct(hi)}"
    if linha.conclusao == "equivalente":
        return f"**Sem diferença relevante.** Diferença de {pct(p)} ({faixa}), dentro da margem de ±5%."
    return f"Diferença estimada de **{pct(p)}** ({faixa})."


def grafico_efeitos(tost, contraste, rotulo, chave):
    """Forest plot: diferença percentual de cada métrica contra a margem de equivalência de ±5%."""
    t = tost[(tost.contraste == contraste) & tost.metrica.isin(NOME_METRICA) & tost.ic90_inferior.notna()].copy()
    if t.empty:
        st.info("Resultados do TOST indisponíveis para este endpoint.")
        return
    for c in ("diferenca", "ic90_inferior", "ic90_superior"):
        t[c + "_pct"] = t[c] / t.referencia * 100
    t = t.iloc[::-1]
    fig = go.Figure()
    fig.add_vrect(x0=-5, x1=5, fillcolor=VERDE, opacity=0.14, line_width=0,
                  annotation_text="margem de equivalência (±5%)", annotation_position="top left")
    fig.add_vline(x=0, line_dash="dot", line_color="gray")
    for r in t.itertuples():
        dentro = r.conclusao == "equivalente"
        fig.add_trace(go.Scatter(
            x=[r.diferenca_pct], y=[NOME_METRICA[r.metrica]], mode="markers", showlegend=False,
            marker=dict(size=14, color=VERDE if dentro else AZUL),
            error_x=dict(type="data", symmetric=False, thickness=3, color=VERDE if dentro else AZUL,
                         array=[r.ic90_superior_pct - r.diferenca_pct],
                         arrayminus=[r.diferenca_pct - r.ic90_inferior_pct]),
            hovertemplate=(f"<b>{NOME_METRICA[r.metrica]}</b><br>diferença {r.diferenca_pct:+.2f}%"
                           f"<br>IC 90%: {r.ic90_inferior_pct:+.2f}% a {r.ic90_superior_pct:+.2f}%<extra></extra>")))
    fig.update_layout(title=f"{rotulo}: diferença em % (ponto) e intervalo de 90% (barra)",
                      xaxis_title="Diferença em relação à referência (%)", yaxis_title=None,
                      xaxis=dict(range=[-9, 9], zeroline=False, ticksuffix="%"))
    mostrar(fig, chave, 480)
    st.caption("Verde: o intervalo cabe inteiro na margem de ±5%, então as duas condições são equivalentes na "
               "prática. Azul: a diferença estimada é pequena, mas o intervalo ultrapassa a margem.")


def painel_fator(df, tost, anova, fator, cores, contraste, titulo, metrica, endpoint, chave):
    base = df[df.endpoint.eq(endpoint)]
    tost = tost[tost.endpoint.eq(endpoint)]
    anova = anova[anova.endpoint.eq(endpoint)] if anova is not None else None
    col1, col2 = st.columns([1, 1])
    linha = tost[(tost.metrica == metrica) & (tost.contraste == contraste)]
    medianas = base.groupby(fator)[metrica].median()
    with col1:
        st.metric(f"Mediana · {list(medianas.index)[0]}", numero(medianas.iloc[0], 1))
    with col2:
        st.metric(f"Mediana · {list(medianas.index)[1]}", numero(medianas.iloc[1], 1),
                  delta=pct((medianas.iloc[1] / medianas.iloc[0] - 1) * 100), delta_color="off")
    if not linha.empty and pd.notna(linha.iloc[0].ic90_inferior):
        st.markdown(frase_veredito(linha.iloc[0]))
    fig = px.violin(base, x=fator, y=metrica, color=fator, color_discrete_map=cores, box=True, points="all",
                    category_orders={fator: list(cores)}, hover_data=["execucao_id", "tratamento"],
                    labels={metrica: NOME_METRICA[metrica]},
                    title=f"{NOME_METRICA[metrica]} em cada execução ({NOME_ENDPOINT[endpoint]})")
    fig.update_traces(meanline_visible=True, jitter=0.35, pointpos=-1.7, spanmode="hard",
                      marker=dict(size=6, opacity=0.7))
    fig.update_layout(showlegend=False, xaxis_title=None)
    q02, q98 = base[metrica].quantile([0.02, 0.98])
    folga = (q98 - q02) * 0.6
    fora = int(((base[metrica] < q02 - folga) | (base[metrica] > q98 + folga)).sum())
    if fora:
        fig.update_yaxes(range=[q02 - folga, base[metrica].max() + folga * 0.3])
    mostrar(fig, f"violino_{chave}", 560)
    st.caption("O violino mostra onde as execuções se concentram. A caixa interna traz mediana e quartis, "
               "a linha tracejada a média e cada ponto é uma execução (48 por grupo)."
               + (f" {fora} execução(ões) muito atípica(s) ficou(aram) abaixo do eixo; use o botão de "
                  "autoescala do gráfico para vê-la(s)." if fora else ""))
    fig = px.ecdf(base, x=metrica, color=fator, color_discrete_map=cores, ecdfmode="standard",
                  hover_data=["execucao_id"], labels={metrica: NOME_METRICA[metrica], "color": ""},
                  title=f"Distribuição acumulada · {NOME_METRICA[metrica]}")
    fig.update_layout(yaxis_title="Fração das execuções até este valor")
    mostrar(fig, f"ecdf_{chave}", 480)
    st.caption("Curvas sobrepostas indicam que as duas condições se comportam do mesmo jeito em toda a "
               "distribuição, e não só na mediana.")
    grafico_efeitos(tost, contraste, titulo, f"efeitos_{chave}")
    with st.expander("Detalhes estatísticos (ANOVA, tamanho do efeito e TOST)"):
        a = anova[anova.metrica.eq(metrica)] if anova is not None else None
        if a is not None and not a.empty:
            st.dataframe(a[["efeito", "teste", "f", "p_holm", "eta2_parcial", "magnitude"]].rename(columns={
                "f": "F", "p_holm": "p ajustado (Holm)", "eta2_parcial": "η² parcial",
                "magnitude": "magnitude do efeito"}), hide_index=True, width="stretch")
        st.dataframe(tost[tost.metrica.eq(metrica) & tost.contraste.isin([contraste, "T1 vs T3", "T1 vs T2"])]
                     [["contraste", "referencia", "margem", "diferenca", "ic90_inferior", "ic90_superior",
                       "p_holm", "conclusao"]], hide_index=True, width="stretch")


def painel_rq1(df, tost, anova, metrica, endpoint):
    st.subheader("RQ1 · A correção (8.4.26 → 8.4.27) altera o desempenho?")
    painel_fator(df, tost, anova, "Versão", COR_VERSAO, "versao", "Efeito da correção", metrica, endpoint, "rq1")


def painel_rq2(df, tost, anova, metrica, endpoint):
    st.subheader("RQ2 · A mitigação (`session.upload_progress.enabled=0`) altera o desempenho?")
    painel_fator(df, tost, anova, "Mitigação", COR_MITIGACAO, "mitigacao", "Efeito da mitigação", metrica,
                 endpoint, "rq2")
    base = df[df.endpoint.eq(endpoint)]
    med = base.groupby(["Versão", "Mitigação"])[metrica].median().unstack()
    ref = med.loc["8.4.26 (vulnerável)", "Desligada"]
    texto = (med / ref - 1) * 100
    fig = go.Figure(go.Heatmap(
        z=texto.values, x=list(med.columns), y=list(med.index), colorscale="RdBu_r", zmid=0, zmin=-5, zmax=5,
        text=[[f"{numero(med.iloc[i, j], 1)}<br>{pct(texto.iloc[i, j])}" for j in range(2)] for i in range(2)],
        texttemplate="%{text}", textfont=dict(size=20),
        hovertemplate="%{y} · mitigação %{x}<br>%{text}<extra></extra>", colorbar=dict(title="% vs T1")))
    fig.update_layout(title=f"Mediana por tratamento e variação contra T1 · {NOME_METRICA[metrica]}",
                      xaxis_title="Mitigação", yaxis_title=None, yaxis=dict(autorange="reversed"))
    mostrar(fig, "calor", 420)
    st.caption("Cada célula é um tratamento do fatorial 2×2. O número em cima é a mediana, e a porcentagem "
               "embaixo é a variação contra T1 (vulnerável, sem mitigação).")


# ---------------------------------------------------------------- RQ3

def painel_rq3(raw):
    st.subheader("RQ3 · Quanto tempo distribuidores levaram para publicar a correção?")
    if raw is None or "incluir_analise" not in raw:
        st.warning("Dados da RQ3 indisponíveis em dados/rq3_correcoes.csv.")
        return
    d = raw[raw.incluir_analise.eq("sim")].copy()
    d["Grupo"] = d.grupo.map(NOME_GRUPO)
    d["corrigiu"] = d.evento.eq(1)
    n = len(d)
    dia0 = int((d.corrigiu & d.tempo_dias.eq(0)).sum())
    ate7 = int((d.corrigiu & d.tempo_dias.le(7)).sum())
    c = st.columns(4)
    c[0].metric("Distribuidores analisados", n)
    c[1].metric("Corrigiram no dia do anúncio", f"{dia0} de {n}")
    c[1].caption(f"{dia0 / n * 100:.0f}% dos distribuidores".replace(".", ","))
    c[2].metric("Corrigiram em até 7 dias", f"{ate7} de {n}")
    c[2].caption(f"{ate7 / n * 100:.0f}% dos distribuidores".replace(".", ","))
    c[3].metric("Mais lento a corrigir", f"{int(d[d.corrigiu].tempo_dias.max())} dias")
    c[3].caption(d.loc[d[d.corrigiu].tempo_dias.idxmax(), "distribuidor"])

    ordem = d.assign(chave=d.tempo_dias.fillna(0)).sort_values(["chave", "Grupo", "distribuidor"],
                                                                 ascending=[False, True, True])
    fig = go.Figure()
    for r in ordem.itertuples():
        cor = COR_GRUPO[r.Grupo]
        fig.add_trace(go.Scatter(x=[0, r.tempo_dias], y=[r.distribuidor] * 2, mode="lines", showlegend=False,
                                 line=dict(color=cor, width=3, dash="solid" if r.corrigiu else "dot"),
                                 hoverinfo="skip"))
    for grupo, sub in ordem.groupby("Grupo"):
        feitos = sub[sub.corrigiu]
        fig.add_trace(go.Scatter(
            x=feitos.tempo_dias, y=feitos.distribuidor, mode="markers", name=grupo,
            marker=dict(size=17, color=COR_GRUPO[grupo], line=dict(width=1, color="white")),
            customdata=feitos[["data_primeira_correcao"]],
            hovertemplate="<b>%{y}</b><br>%{x} dia(s) após 21/10/2026<br>correção em %{customdata[0]}<extra></extra>"))
    pend = ordem[~ordem.corrigiu]
    if not pend.empty:
        fig.add_trace(go.Scatter(
            x=pend.tempo_dias, y=pend.distribuidor, mode="markers+text", name="Sem correção até a coleta",
            marker=dict(size=17, color="white", symbol="x-thin-open", line=dict(width=3, color=VERMELHO)),
            text=[f"{int(v)} dias sem correção" for v in pend.tempo_dias], textposition="middle right",
            hovertemplate="<b>%{y}</b><br>sem correção após %{x} dias<extra></extra>"))
    fig.update_layout(title="Dias até a primeira correção publicada, por distribuidor",
                      xaxis_title="Dias desde o anúncio do php.net (21/10/2026)", yaxis_title=None,
                      xaxis=dict(range=[-1, max(40, d.tempo_dias.max() + 8)]))
    mostrar(fig, "rq3_dias", 150 + 38 * len(ordem))
    st.caption("Cada linha é um distribuidor. O ponto marca o dia em que a primeira correção foi publicada. "
               "A linha tracejada com X indica que, até a data da coleta, ainda não havia correção publicada.")

    dias = np.arange(0, int(d.tempo_dias.max()) + 1)
    fig = go.Figure()
    series = [("Todos os distribuidores", d, "#222222")] + [(g, s, COR_GRUPO[g]) for g, s in d.groupby("Grupo")]
    for nome, sub, cor in series:
        frac = [((sub.corrigiu) & (sub.tempo_dias <= t)).mean() * 100 for t in dias]
        fig.add_trace(go.Scatter(x=dias, y=frac, name=f"{nome} (n={len(sub)})", mode="lines",
                                 line=dict(color=cor, width=5 if nome.startswith("Todos") else 3, shape="hv"),
                                 fill="tozeroy" if nome.startswith("Todos") else None,
                                 fillcolor="rgba(0,0,0,0.05)",
                                 hovertemplate="%{y:.0f}% já corrigiram até o dia %{x}<extra>" + nome + "</extra>"))
    fig.update_layout(title="Porcentagem de distribuidores que já publicaram a correção",
                      xaxis_title="Dias desde o anúncio (21/10/2026)", yaxis_title="% já corrigidos",
                      yaxis=dict(range=[0, 105], ticksuffix="%"), hovermode="x unified")
    mostrar(fig, "rq3_acumulado", 520)
    st.caption("A curva sobe quando um distribuidor publica a correção. Quanto mais rápido ela chega a 100%, "
               "menor a janela em que os usuários ficam sem correção disponível.")
    with st.expander("Detalhes estatísticos (Kaplan–Meier e log-rank)"):
        for nome in ["rq3_km_tabela.csv", "rq3_logrank.csv"]:
            t = carregar_csv(RESULTADOS / nome)
            if t is not None:
                if nome.startswith("rq3_km"):
                    t = t.drop_duplicates(["analise", "grupo"])[[
                        "analise", "grupo", "n", "eventos", "censurados", "mediana_dias",
                        "ic95_mediana_inferior", "ic95_mediana_superior"]]
                st.dataframe(t, hide_index=True, width="stretch")


# ---------------------------------------------------------------- Software / método / impacto

def aba_software():
    st.subheader("O software estudado: PHP em produção")
    st.markdown("O **PHP** é o interpretador que executa a maior parte das aplicações web. O estudo mede o "
                "software **em operação**, e não o seu repositório. Em 21/10/2026 o projeto publicou correções "
                "para duas falhas críticas de execução remota (CVE-2026-109618 e CVE-2026-109619, CVSS 9.2), "
                "apelidadas de **PHP2Shell** e incluídas na lista da CISA de vulnerabilidades exploradas.")
    docker = carregar_csv(DADOS / "evidencias_docker.csv")
    pulls = dict(zip(docker.imagem, docker.pulls)) if docker is not None else {}
    c = st.columns(4)
    c[0].metric("Sites que usam PHP", "68,1%")
    c[1].metric("Sites em WordPress", "38,5%")
    c[2].metric("Downloads (Docker Hub)", f"{pulls.get('php', 1407362567) / 1e9:.2f} bi".replace(".", ","))
    c[3].metric("Instâncias expostas", "22,6 mi")
    st.caption("Sites que usam PHP: % dos sites com linguagem de servidor conhecida. Sites em WordPress: % de todos os sites. "
               "Downloads: imagem oficial `php`. Instâncias expostas: potencialmente vulneráveis ao PHP2Shell. "
               "Fontes (acesso em 17/11/2026): W3Techs, Docker Hub e Palo Alto Unit 42.")
    ev = carregar_csv(DADOS / "evidencias_php.csv")
    if ev is not None:
        st.markdown("##### Três critérios: real, em operação e de alto impacto")
        ev = ev.assign(ramo=ev.ramo.astype(str), recebeu=ev.recebeu_correcao_php2shell.eq("sim"))
        fig = go.Figure()
        hoje = pd.Timestamp("2026-11-17")
        for r in ev.sort_values("ramo", ascending=False).itertuples():
            ini, fim = pd.Timestamp(r.lancamento_ramo), pd.Timestamp(r.fim_suporte_seguranca)
            fig.add_trace(go.Scatter(
                x=[ini, fim], y=[f"PHP {r.ramo}"] * 2, mode="lines+markers", showlegend=False,
                line=dict(width=12, color=VERDE if r.recebeu_correcao_php2shell == "sim" else VERMELHO),
                marker=dict(size=1),
                hovertemplate=(f"<b>PHP {r.ramo}</b><br>lançado em {r.lancamento_ramo}<br>segurança até "
                               f"{r.fim_suporte_seguranca}<br>última versão {r.ultima_versao}<extra></extra>")))
        fig.add_vline(x=hoje.timestamp() * 1000, line_dash="dash", line_color="gray",
                      annotation_text="17/11/2026")
        fig.update_layout(title="Ramos do PHP em operação (verde: receberam a correção; vermelho: não receberam)",
                          xaxis_title="Ciclo de vida do ramo", yaxis_title=None)
        mostrar(fig, "ramos", 420)
        st.caption("Quatro ramos mantidos (8.2 a 8.5) receberam a correção em 21/10/2026. Os ramos 7.4, 8.0 e 8.1 "
                   "estão em fim de vida e não receberam a correção oficial.")


def aba_metodo():
    st.subheader("Pergunta de pesquisa e caminho escolhido")
    st.markdown("**Corrigir o PHP2Shell custa desempenho? E quanto tempo a correção levou para chegar a quem usa?** "
                "O estudo combina dois caminhos: um **experimento controlado** no ambiente do grupo (RQ1 e RQ2) "
                "e a **análise de dados de operação** públicos (RQ3).")
    c = st.columns(3)
    c[0].info("**RQ1.** A correção (8.4.26 → 8.4.27) altera vazão, latência e memória de um WordPress?")
    c[1].info("**RQ2.** A mitigação `session.upload_progress.enabled=0` altera o desempenho?")
    c[2].info("**RQ3.** Quanto tempo distribuições Linux, nuvens e hospedagens levaram para publicar a correção?")
    st.markdown("##### GQM")
    st.markdown("- **G1 (experimento):** analisar o PHP 8.4 (vulnerável e corrigido), para avaliar o desempenho "
                "(vazão, latência e memória), do ponto de vista de quem opera PHP em produção, com WordPress em "
                "Docker.\n"
                "- **G2 (operação):** analisar a publicação da correção por distribuidores, para caracterizar o "
                "tempo até a correção ficar disponível, a partir de 21/10/2026.")
    st.markdown("##### Desenho do experimento (fatorial 2×2, 24 repetições por tratamento)")
    st.dataframe(TRATAMENTOS, hide_index=True, width="stretch")
    st.caption("96 execuções em ordem aleatória (semente 42), cada uma com 30 s de aquecimento e 60 s de medição, "
               "10 usuários virtuais no k6. O k = 24 veio da análise de poder com a variabilidade do piloto.")
    st.markdown("##### As 7 categorias da pesquisa")
    st.dataframe(pd.DataFrame({
        "Categoria": ["Natureza", "Objetivos", "Abordagem", "Procedimentos", "Tempo", "Controle",
                      "Nível de evidência"],
        "Classificação": ["Aplicada", "Explicativa (RQ1/RQ2) e descritiva (RQ3)", "Quantitativa",
                          "Experimental (RQ1/RQ2) e documental (RQ3)",
                          "Transversal (RQ1/RQ2) e longitudinal retrospectivo (RQ3)",
                          "Alto, em laboratório (RQ1/RQ2); nenhum (RQ3)",
                          "Experimento controlado (RQ1/RQ2); estudo observacional (RQ3)"],
        "Por quê": ["Apoia a decisão de atualizar o PHP e aplicar a mitigação.",
                    "O experimento investiga causa e efeito. A RQ3 descreve como a correção se espalhou.",
                    "Todas as métricas são numéricas.",
                    "Manipulamos versão e mitigação. A RQ3 usa boletins e bases públicas.",
                    "Uma janela de medição única no experimento. A RQ3 acompanha desde 21/10/2026.",
                    "O grupo controla ambiente, carga e ordem. Na RQ3 só observa.",
                    "O experimento permite inferência causal no ambiente testado. A RQ3 só associação."],
    }), hide_index=True, width="stretch")
    st.markdown("##### O que foi reaproveitado dos laboratórios anteriores")
    st.dataframe(pd.DataFrame({
        "Laboratório": ["Lab 01", "Lab 03", "Lab 04"],
        "Reaproveitado": ["Coleta automatizada por API e Kanban no GitHub Projects",
                          "Lead time e recuperação (DORA), aplicados ao tempo até a correção",
                          "Análise de poder por simulação para definir k, escolha do teste e este dashboard"],
    }), hide_index=True, width="stretch")


def aba_impacto():
    st.subheader("O que o resultado significa para quem usa PHP")
    impacto = carregar_csv(RESULTADOS / "impacto.csv")
    if impacto is None or impacto.empty:
        st.info("Gere resultados/impacto.csv com `python scripts/impacto.py`.")
        return
    sites = impacto[impacto.unidade.str.contains("% d", na=False) & impacto.secao.eq("Exposição")]
    fig = px.bar(sites, x="valor", y="indicador", orientation="h", text="valor", color_discrete_sequence=[AZUL],
                 labels={"valor": "% dos sites", "indicador": ""},
                 title="Exposição: parcela dos sites afetada")
    fig.update_traces(texttemplate="%{x:.1f}%", textposition="outside")
    fig.update_layout(xaxis=dict(range=[0, 100], ticksuffix="%"))
    mostrar(fig, "impacto_barras", 330)
    for secao, sub in impacto.groupby("secao", sort=False):
        st.markdown(f"##### {secao}")
        destaque = sub.head(3)
        for col, r in zip(st.columns(len(destaque)), destaque.itertuples()):
            col.metric(r.indicador, numero(r.valor, 0) if r.valor >= 1000 else f"{r.valor:g}".replace(".", ","))
            col.caption(r.unidade)
        for r in sub.itertuples():
            st.markdown(f"- {r.leitura}")
        with st.expander(f"Como foi calculado e fontes · {secao}"):
            st.dataframe(sub[["indicador", "valor", "unidade", "como_foi_calculado", "fonte", "limitacao"]],
                         hide_index=True, width="stretch")
    st.markdown("##### O que não é possível afirmar")
    st.markdown("- O experimento mede **uma máquina, uma instalação WordPress e o ramo 8.4**. Não estima o efeito "
                "em outras aplicações PHP, configurações ou cargas de produção.\n"
                "- Os boletins mostram **quando a correção ficou disponível**, não quando os servidores foram "
                "atualizados nem quantos continuam expostos.\n"
                "- Os números do W3Techs só cobrem sites que revelam a versão do PHP.")


AMEACAS = {
    "Conclusão": ["A carga é de 10 usuários virtuais e a variação entre execuções limita a precisão do p99. Com "
                  "k = 24 o p99 tem poder de cerca de 42% para provar equivalência em ±5%.",
                  "Há muitos testes (métricas × endpoints), e por isso as decisões usam p ajustado por Holm.",
                  "A RQ3 tem só 14 distribuidores e 13 correções observadas. Nuvem e hospedagem têm 3 e 2 casos."],
    "Interna": ["Ruído da máquina e ordem dos tratamentos: contêineres e volumes recriados a cada execução e "
                "ordem aleatória com semente fixa.",
                "Carga e servidor dividem o mesmo notebook (4 núcleos físicos, 7,79 GB de RAM).",
                "A porta 8080 estava ocupada por outro serviço, e o experimento rodou na porta 8081."],
    "Construto": ["A carga sintética do k6 pode não representar o tráfego real de um WordPress.",
                  "Na RQ3, a data do boletim pode não ser a data em que o pacote chegou ao usuário.",
                  "p95 e p99 medem a cauda da latência, e a memória é amostrada via `docker stats`."],
    "Externa": ["Uma máquina, uma aplicação (WordPress) e um ramo (8.4).",
                "O W3Techs só enxerga sites que expõem a versão do PHP.",
                "A amostra de distribuidores é de conveniência e não representa hospedagens menores."],
}


def aba_ameacas():
    st.subheader("Ameaças à validade e limitações")
    for tipo, itens in AMEACAS.items():
        with st.expander(f"Validade {tipo.lower()}", expanded=True):
            for item in itens:
                st.markdown(f"- {item}")
    st.markdown("**Ética:** nenhum exploit foi escrito ou executado. A carga atingiu apenas os contêineres "
                "locais do grupo e as coletas externas respeitaram 1 requisição por segundo.")


# ---------------------------------------------------------------- app

def main():
    st.set_page_config(page_title="LAB05 — Custo da correção do PHP2Shell", page_icon="🛡️", layout="wide")
    st.title("Corrigir o PHP2Shell custa desempenho?")
    st.caption("Experimento com WordPress em Docker (PHP 8.4.26 × 8.4.27) e análise do tempo até a correção "
               "publicada · 96 execuções · 14 distribuidores")
    df, origem = preparar_desempenho()
    tost = anova = None
    if df is not None:
        tost = fonte_desempenho(carregar_csv(RESULTADOS / "rq1_rq2_tost.csv"), origem)
        anova = fonte_desempenho(carregar_csv(RESULTADOS / "rq1_rq2_anova.csv"), origem)
    with st.sidebar:
        st.header("Filtros do experimento")
        endpoint = st.radio("Endpoint", list(NOME_ENDPOINT), format_func=NOME_ENDPOINT.get,
                            help="Vale para as abas RQ1 e RQ2.")
        metrica = st.selectbox("Métrica", list(NOME_METRICA), index=2, format_func=NOME_METRICA.get)
        st.caption("A aba RQ3 mostra todos os distribuidores.")
    abas = st.tabs(["O software", "Pergunta e método", "RQ1 · Correção", "RQ2 · Mitigação",
                    "RQ3 · Tempo até a correção", "Impacto", "Ameaças e limitações"])
    with abas[0]:
        aba_software()
    with abas[1]:
        aba_metodo()
    with abas[2]:
        if df is None or tost is None:
            st.warning("Execute scripts/reproduzir.py para gerar os resultados de desempenho.")
        else:
            c = st.columns(3)
            geral = df[df.endpoint.eq("geral")]
            c[0].metric("Execuções analisadas", df.execucao_id.nunique())
            c[1].metric("Taxa de erro HTTP", f"{geral.taxa_erro.mean():.2%}".replace(".", ","))
            c[2].metric("Repetições por tratamento", int(geral.groupby("tratamento").size().min()))
            painel_rq1(df, tost, anova, metrica, endpoint)
    with abas[3]:
        if df is not None and tost is not None:
            painel_rq2(df, tost, anova, metrica, endpoint)
    with abas[4]:
        painel_rq3(carregar_csv(DADOS / "rq3_correcoes.csv"))
    with abas[5]:
        aba_impacto()
    with abas[6]:
        aba_ameacas()


if __name__ == "__main__":
    main()
