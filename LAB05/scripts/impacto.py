"""Traduz os resultados do estudo em impacto para quem usa PHP (LAB05S03, Lucas).

Cruza os resultados das RQs com números públicos e gera uma tabela de indicadores, cada um com
a leitura em linguagem simples, como foi calculado, a fonte e o que NÃO dá para afirmar.

Entradas (o que não existir vira "aguardando dados", sem quebrar o script):
- dados/evidencias_php.csv, dados/evidencias_docker.csv    (S01, scripts/evidencias_php.py)
- dados/rq3_correcoes.csv                                  (S02, scripts/coleta_correcoes.py)
- resultados/rq3_km_tabela.csv                             (S02, scripts/analise_rq3.py)
- resultados/rq1_rq2_tost.csv                              (S02, scripts/analise_rq1_rq2.py)
- Números do W3Techs e da Unit 42 abaixo (registrados à mão: o W3Techs não permite extração
  automatizada), com a data de acesso.

Saída: resultados/impacto.csv (lida pela aba "Impacto" do app.py) e um resumo no terminal.

Uso (a partir da pasta LAB05):
    python scripts/impacto.py
"""
import argparse
import math
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / "dados"
RESULTADOS = RAIZ / "resultados"
ARQ_EVIDENCIAS = DADOS / "evidencias_php.csv"
ARQ_DOCKER = DADOS / "evidencias_docker.csv"
ARQ_CORRECOES = DADOS / "rq3_correcoes.csv"
ARQ_KM = RESULTADOS / "rq3_km_tabela.csv"
ARQ_TOST = RESULTADOS / "rq1_rq2_tost.csv"
ARQ_SAIDA = RESULTADOS / "impacto.csv"

# ----------------------------------------------------------------------------------------------
# Números públicos registrados à mão (fonte + data de acesso)
# ----------------------------------------------------------------------------------------------
URL_W3TECHS_PHP = "https://w3techs.com/technologies/details/pl-php"
URL_W3TECHS_PHP8 = "https://w3techs.com/technologies/details/pl-php/8"
URL_W3TECHS_WP = "https://w3techs.com/technologies/details/cm-wordpress"
UNIT42 ="https://unit42.paloaltonetworks.com/cve-2026-109618-cve-2026-109619/"
ACESSO_W3TECHS = "2026-11-17"
ACESSO_UNIT42 = "2026-11-28"

PHP_SITES_PCT = 68.1        # % dos sites cuja linguagem de servidor é conhecida
WORDPRESS_SITES_PCT = 38.5  # % de todos os sites
INSTANCIAS_EXPOSTAS = 22_600_000  # "over 22.6 million exposed instances potentially vulnerable"

# Versões do PHP entre os sites que usam PHP (W3Techs, 17/11/2026)
W3TECHS_MAIORES = {"8": 67.9, "7": 24.8, "5": 7.3, "4": 0.1}          # % dos sites PHP
W3TECHS_PHP8 = {"8.0": 5.1, "8.1": 13.2, "8.2": 25.8, "8.3": 35.6,     # % dos sites PHP 8
                "8.4": 13.1, "8.5": 7.3}

# ----------------------------------------------------------------------------------------------
# Como ler os resultados da RQ1/RQ2 (saída de analise_rq1_rq2.py)
# ----------------------------------------------------------------------------------------------
ENDPOINT = "geral"
# Contrastes simples, que são as decisões reais de quem opera PHP:
#   RQ1: atualizar de 8.4.26 para 8.4.27 (sem mitigação)  -> T1 vs T3
#   RQ2: ligar a mitigação na versão vulnerável           -> T1 vs T2
CONTRASTES_IMPACTO = {"RQ1": ("T1 vs T3", "correção (8.4.26 → 8.4.27)"),
                      "RQ2": ("T1 vs T2", "mitigação (session.upload_progress.enabled=0)")}
METRICAS_IMPACTO = {"p95_ms": "latência p95", "rps": "vazão (requisições/s)"}

COLUNAS = ["secao", "indicador", "valor", "unidade", "limite_inferior", "limite_superior", "situacao",
           "leitura", "como_foi_calculado", "fonte", "limitacao"]


def linha(secao, indicador, valor, unidade, leitura, como, fonte, limitacao="",
          situacao="calculado", inferior="", superior=""):
    return dict(secao=secao, indicador=indicador, valor=valor, unidade=unidade, limite_inferior=inferior,
                limite_superior=superior, situacao=situacao, leitura=leitura, como_foi_calculado=como,
                fonte=fonte, limitacao=limitacao)


def pct(x, casas=1):
    """12.3456 -> '12,3' (formato brasileiro para as frases)."""
    return f"{x:.{casas}f}".replace(".", ",")


def numero_grande(x):
    """22_600_000 -> '22,6 milhões'; 1_407_362_567 -> '1,41 bilhão'."""
    if x >= 1e9:
        valor = pct(x / 1e9, 2)
        return valor + (" bilhão" if x < 2e9 else " bilhões")
    return pct(x / 1e6, 1) + " milhões"


# ----------------------------------------------------------------------------------------------
# Exposição: sites em ramos sem correção oficial
# ----------------------------------------------------------------------------------------------

def percentual_sites_sem_correcao(evidencias, maiores=W3TECHS_MAIORES, php8=W3TECHS_PHP8):
    """% dos sites PHP em ramos que NÃO receberam a correção oficial do php.net.

    Um ramo conta como "sem correção" se aparece em evidencias_php.csv com
    recebeu_correcao_php2shell = "não". Uma versão principal inteira (ex.: 7, 5, 4) conta como
    sem correção quando nenhum ramo dela recebeu a correção.
    """
    corrigidos = set(evidencias.loc[evidencias.recebeu_correcao_php2shell.eq("sim"), "ramo"].astype(str))
    sem = set(evidencias.loc[evidencias.recebeu_correcao_php2shell.eq("não"), "ramo"].astype(str))
    total = 0.0
    for maior, parcela in maiores.items():
        if maior == "8":
            total += parcela * sum(v for ramo, v in php8.items() if ramo in sem) / 100
        elif not any(r.split(".")[0] == maior for r in corrigidos):
            total += parcela
    return total


def indicadores_exposicao(evidencias, docker):
    linhas = []
    if evidencias is None:
        return [linha("Exposição", "Sites PHP em ramos sem correção oficial", "", "%", "",
                      "", ARQ_EVIDENCIAS.name, situacao="aguardando dados")]
    sem_pct = percentual_sites_sem_correcao(evidencias)
    ramos_sem = ", ".join(sorted(evidencias.loc[evidencias.recebeu_correcao_php2shell.eq("não"), "ramo"].astype(str)))
    limitacao_w3 = ("O W3Techs só enxerga a versão em sites que a revelam (ex.: cabeçalho X-Powered-By). "
                    "'Sem correção oficial' não é 'sem correção disponível': cPanel, Plesk e Red Hat "
                    "publicaram backports para ramos em fim de vida.")
    linhas.append(linha(
        "Exposição", "Sites PHP em ramos sem correção oficial", round(sem_pct, 1), "% dos sites PHP",
        f"Cerca de {pct(sem_pct)}% dos sites em PHP rodam um ramo que não recebeu a correção oficial do php.net.",
        f"PHP 7, 5 e 4 inteiros + a parcela do PHP 8 nos ramos {ramos_sem} (W3Techs, acesso {ACESSO_W3TECHS}); "
        f"ramos sem correção lidos de {ARQ_EVIDENCIAS.name}",
        f"{URL_W3TECHS_PHP} ; {URL_W3TECHS_PHP8} ; {ARQ_EVIDENCIAS.name}", limitacao_w3))
    geral = PHP_SITES_PCT * sem_pct / 100
    linhas.append(linha(
        "Exposição", "Sites (com linguagem conhecida) em PHP sem correção oficial", round(geral, 1), "% dos sites",
        f"Isso equivale a cerca de {pct(geral)}% de todos os sites cuja linguagem de servidor é conhecida.",
        f"{pct(PHP_SITES_PCT)}% (sites com PHP) × {pct(sem_pct)}%", URL_W3TECHS_PHP, limitacao_w3))
    linhas.append(linha(
        "Exposição", "Instâncias potencialmente vulneráveis (Unit 42)", INSTANCIAS_EXPOSTAS, "instâncias",
        f"A Palo Alto Networks identificou mais de {numero_grande(INSTANCIAS_EXPOSTAS)} de instâncias expostas "
        "potencialmente vulneráveis.",
        f"número publicado pela Unit 42 (acesso {ACESSO_UNIT42})", UNIT42,
        "Telemetria de um único fornecedor, no momento da publicação; não diz quantas foram atualizadas depois.",
        situacao="fonte pública"))
    linhas.append(linha(
        "Exposição", "Sites que usam WordPress", WORDPRESS_SITES_PCT, "% de todos os sites",
        f"O WordPress, a aplicação usada no experimento, roda em {pct(WORDPRESS_SITES_PCT)}% de todos os sites.",
        f"W3Techs (acesso {ACESSO_W3TECHS})", URL_W3TECHS_WP,
        "Justifica a escolha do WordPress, mas o experimento usa uma única instalação dele.",
        situacao="fonte pública"))
    if docker is not None:
        for d in docker.itertuples():
            linhas.append(linha(
                "Exposição", f"Downloads da imagem oficial '{d.imagem}' no Docker Hub", int(d.pulls), "downloads",
                f"A imagem oficial '{d.imagem}' já foi baixada {numero_grande(int(d.pulls))} de vezes.",
                f"pull_count da API do Docker Hub (coleta {d.data_coleta})", ARQ_DOCKER.name,
                "Downloads acumulados não são instalações ativas.", situacao="fonte pública"))
    return linhas


# ----------------------------------------------------------------------------------------------
# RQ3: tempo até a correção ficar disponível
# ----------------------------------------------------------------------------------------------

def resumo_rq3(correcoes):
    """Números da RQ3 a partir de dados/rq3_correcoes.csv (só as linhas com incluir_analise = sim)."""
    df = correcoes[correcoes.incluir_analise.eq("sim")].copy()
    df["evento"] = pd.to_numeric(df.evento, errors="coerce")
    df["tempo_dias"] = pd.to_numeric(df.tempo_dias, errors="coerce")
    df["dias_ate_ultima_correcao"] = pd.to_numeric(df.dias_ate_ultima_correcao, errors="coerce")
    corrigiram = df[df.evento.eq(1)]
    pendentes = pd.to_numeric(correcoes.pendentes, errors="coerce").fillna(0)
    com_pendentes = correcoes.loc[pendentes.gt(0), "distribuidor"].tolist()
    mais_lento = corrigiram.loc[corrigiram.tempo_dias.idxmax()] if len(corrigiram) else None
    cobertura = corrigiram.dropna(subset=["dias_ate_ultima_correcao"])
    ultimo = cobertura.loc[cobertura.dias_ate_ultima_correcao.idxmax()] if len(cobertura) else None
    return {
        "n": len(df),
        "corrigiram": len(corrigiram),
        "dia0": int(corrigiram.tempo_dias.eq(0).sum()),
        "ate7": int(corrigiram.tempo_dias.le(7).sum()),
        "censurados": df.loc[df.evento.eq(0), "distribuidor"].tolist(),
        "fora": correcoes.loc[correcoes.incluir_analise.ne("sim"), "distribuidor"].tolist(),
        "mais_lento": None if mais_lento is None else (mais_lento.distribuidor, int(mais_lento.tempo_dias),
                                                       mais_lento.get("precisao_data", "")),
        "cobertura_max": None if ultimo is None else (ultimo.distribuidor, int(ultimo.dias_ate_ultima_correcao)),
        "pendentes": int(pendentes.sum()),
        "com_pendentes": com_pendentes,
        "data_corte": correcoes.data_corte.dropna().iloc[0] if correcoes.data_corte.notna().any() else "",
    }


def medianas_km(km):
    """{grupo: (mediana, ic_inf, ic_sup, n)} da análise principal de analise_rq3.py."""
    principal = km[km.analise.eq("Principal")].drop_duplicates("grupo")
    return {r.grupo: (r.mediana_dias, r.ic95_mediana_inferior, r.ic95_mediana_superior, int(r.n))
            for r in principal.itertuples()}


def indicadores_rq3(correcoes, km):
    if correcoes is None:
        return [linha("RQ3", "Distribuidores que corrigiram no dia do anúncio", "", "%", "", "",
                      ARQ_CORRECOES.name, situacao="aguardando dados")]
    r = resumo_rq3(correcoes)
    fonte = ARQ_CORRECOES.name
    lim_divulgacao = ("Corrigir no dia 0 reflete a divulgação coordenada (aviso antecipado às distribuições), "
                      "não a velocidade de reação. A RQ3 mede quando a correção ficou disponível, não quando "
                      "os servidores foram atualizados.")
    linhas = [
        linha("RQ3", "Distribuidores que corrigiram no dia do anúncio", round(100 * r["dia0"] / r["n"], 1),
              "% dos distribuidores",
              f"{r['dia0']} de {r['n']} distribuidores ({pct(100 * r['dia0'] / r['n'], 0)}%) publicaram a correção "
              "no mesmo dia do anúncio do php.net (21/10/2026).",
              f"tempo_dias = 0 e evento = 1, entre os {r['n']} distribuidores na análise", fonte, lim_divulgacao),
        linha("RQ3", "Distribuidores que corrigiram em até 7 dias", round(100 * r["ate7"] / r["n"], 1),
              "% dos distribuidores",
              f"{r['ate7']} de {r['n']} ({pct(100 * r['ate7'] / r['n'], 0)}%) corrigiram em até uma semana.",
              "tempo_dias ≤ 7 e evento = 1", fonte, lim_divulgacao),
    ]
    if r["mais_lento"]:
        nome, dias, precisao = r["mais_lento"]
        aviso = " (limite superior: a data exata não foi publicada)" if precisao == "limite_superior" else ""
        linhas.append(linha(
            "RQ3", "Maior tempo até a 1ª correção", dias, "dias",
            f"O mais lento a publicar a 1ª correção foi {nome}: {dias} dias{aviso}.",
            "maior tempo_dias entre os que corrigiram", fonte,
            "Amostra de conveniência de 16 distribuidores; não representa hospedagens menores."))
    if r["cobertura_max"]:
        nome, dias = r["cobertura_max"]
        linhas.append(linha(
            "RQ3", "Maior tempo até cobrir todos os produtos", dias, "dias",
            f"Corrigir o 1º produto foi rápido, mas cobrir todos levou até {dias} dias ({nome}).",
            "maior dias_ate_ultima_correcao (último aviso publicado até a data de corte)", fonte,
            "Só conta produtos que receberam aviso até a data de corte."))
    if r["censurados"]:
        linhas.append(linha(
            "RQ3", "Distribuidores sem correção publicada", len(r["censurados"]), "distribuidores",
            f"Na data de corte ({r['data_corte']}), {', '.join(r['censurados'])} ainda não tinha correção publicada.",
            "evento = 0 (censurado)", fonte,
            "Ausência de evidência não é ausência de correção: pode ter corrigido sem anunciar."))
    if r["pendentes"]:
        linhas.append(linha(
            "RQ3", "Produtos sem correção prevista", r["pendentes"], "produtos",
            f"{r['pendentes']} produtos estão marcados pelo próprio distribuidor como sem correção prevista "
            f"({', '.join(r['com_pendentes'])}).",
            "soma da coluna pendentes", fonte,
            "Só os distribuidores cuja fonte informa produtos pendentes entram nesta conta."))
    if km is not None:
        for grupo, (mediana, inf, sup, n) in medianas_km(km).items():
            if pd.isna(mediana):
                continue
            ic = (f"de {pct(inf, 0)} dia(s) a não estimável" if pd.isna(sup)
                  else f"{pct(inf, 0)} a {pct(sup, 0)} dia(s)")
            quando = "no próprio dia do anúncio" if mediana == 0 else f"em até {pct(mediana, 0)} dias"
            linhas.append(linha(
                "RQ3", f"Mediana até a 1ª correção — {grupo}", mediana, "dias",
                f"{grupo} (n = {n}): metade dos distribuidores corrigiu {quando} (IC 95% da mediana: {ic}).",
                "Kaplan-Meier (análise principal de analise_rq3.py)", ARQ_KM.name,
                "Grupos pequenos: log-rank de baixo poder, não conclusivo.",
                inferior=inf, superior="" if pd.isna(sup) else sup))
    else:
        linhas.append(linha("RQ3", "Mediana até a 1ª correção", "", "dias", "", "rode scripts/analise_rq3.py",
                            ARQ_KM.name, situacao="aguardando dados"))
    return linhas


# ----------------------------------------------------------------------------------------------
# RQ1 e RQ2: custo da correção e da mitigação
# ----------------------------------------------------------------------------------------------

def variacao_percentual(diferenca, referencia):
    if referencia in (0, None) or pd.isna(referencia) or pd.isna(diferenca):
        return math.nan
    return 100 * diferenca / referencia


def capacidade_extra(delta_rps_pct):
    """% de servidores a mais para atender a mesma carga, dado o efeito na vazão (rps)."""
    if pd.isna(delta_rps_pct) or delta_rps_pct >= 0:
        return 0.0
    return 100 * (1 / (1 + delta_rps_pct / 100) - 1)


def frase_custo(o_que, metrica, delta, conclusao):
    """o_que: 'correção (...)' ou 'mitigação (...)', ambos femininos."""
    if conclusao == "equivalente":
        return (f"Com a {o_que}, a {metrica} ficou equivalente (diferença dentro de ±5%, TOST): "
                "não há custo de desempenho relevante.")
    if conclusao == "não equivalente":
        sentido = "aumentou" if delta > 0 else "diminuiu"
        return f"Com a {o_que}, a {metrica} {sentido} {pct(abs(delta))}% (fora da margem de ±5%)."
    return (f"Com a {o_que}, não foi possível concluir se a {metrica} mudou: o intervalo de confiança "
            "ultrapassa a margem de ±5% (precisa de mais repetições).")


def indicadores_rq1_rq2(tost):
    linhas = []
    for rq, (contraste, o_que) in CONTRASTES_IMPACTO.items():
        for metrica, nome in METRICAS_IMPACTO.items():
            indicador = f"Efeito da {o_que} na {nome}"
            sel = None if tost is None else tost[tost.endpoint.eq(ENDPOINT) & tost.metrica.eq(metrica)
                                                  & tost.contraste.eq(contraste)]
            if sel is None or sel.empty:
                linhas.append(linha(rq, indicador, "", "%", "",
                                    "rode scripts/analise_rq1_rq2.py depois da coleta completa",
                                    ARQ_TOST.name, situacao="aguardando dados"))
                continue
            t = sel.iloc[0]
            delta = variacao_percentual(t.diferenca, t.referencia)
            inf = variacao_percentual(t.ic90_inferior, t.referencia)
            sup = variacao_percentual(t.ic90_superior, t.referencia)
            avisos = str(t.get("avisos", "") or "")
            provisorio = "PILOTO" in avisos.upper() or "provisório" in avisos
            linhas.append(linha(
                rq, indicador, round(delta, 2), "%", frase_custo(o_que, nome, delta, t.conclusao),
                f"diferença de médias / mediana de referência ({contraste}, endpoint {ENDPOINT}); "
                f"IC 90% do TOST; conclusão: {t.conclusao}",
                ARQ_TOST.name,
                "Uma máquina, um ramo (8.4) e uma aplicação (WordPress): vale como diferença relativa, "
                "não como número absoluto de produção." + (f" Aviso da análise: {avisos}" if avisos else ""),
                situacao="provisório" if provisorio else "calculado",
                inferior=round(inf, 2), superior=round(sup, 2)))
            if metrica == "rps" and t.conclusao == "não equivalente" and delta < 0:
                extra = capacidade_extra(delta)
                linhas.append(linha(
                    rq, f"Capacidade extra necessária com a {o_que}", round(extra, 2), "% de servidores",
                    f"Para atender a mesma carga, seriam necessários cerca de {pct(extra)}% mais servidores.",
                    "1 / (1 + Δrps) − 1", ARQ_TOST.name,
                    "Supõe que a carga escala de forma linear com o número de servidores.",
                    situacao="provisório" if provisorio else "calculado"))
    return linhas


# ----------------------------------------------------------------------------------------------

def ler(caminho, texto=False):
    """Lê um CSV ou devolve None se ele ainda não existe. texto=True evita que '8.0' vire o número 8.0."""
    if not caminho.is_file():
        return None
    return pd.read_csv(caminho, dtype=str, keep_default_na=False) if texto else pd.read_csv(caminho)


def montar(evidencias, docker, correcoes, km, tost):
    return pd.DataFrame(indicadores_exposicao(evidencias, docker) + indicadores_rq3(correcoes, km)
                        + indicadores_rq1_rq2(tost), columns=COLUNAS)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # setas e acentos quebram no console cp1252 do Windows
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada-rq3", type=Path, default=ARQ_CORRECOES)
    parser.add_argument("--saida", type=Path, default=RESULTADOS)
    args = parser.parse_args()
    km = args.saida / ARQ_KM.name
    tost = args.saida / ARQ_TOST.name
    saida = args.saida / ARQ_SAIDA.name
    tabela = montar(ler(ARQ_EVIDENCIAS, texto=True), ler(ARQ_DOCKER), ler(args.entrada_rq3, texto=True),
                    ler(km), ler(tost))
    args.saida.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(saida, index=False, encoding="utf-8")

    for secao, grupo in tabela.groupby("secao", sort=False):
        print(f"\n== {secao} ==")
        for r in grupo.itertuples():
            texto = r.leitura if r.leitura else f"{r.indicador}: {r.situacao} ({r.como_foi_calculado})"
            print(f" - {texto}")
    aguardando = tabela.situacao.eq("aguardando dados").sum()
    print(f"\n{len(tabela)} indicadores ({aguardando} aguardando dados). Salvo em {saida}")


if __name__ == "__main__":
    main()
