"""Reproduz as análises do LAB05 a partir dos CSVs existentes."""

import argparse
import csv
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from time import perf_counter

from analise_rq1_rq2 import LEGADO, METRICAS, PILOTO as AVISO_PILOTO, assinatura
from executar_benchmarks import RAIZ_LAB05

BRUTOS = RAIZ_LAB05 / "dados/brutos/dados.csv"
PILOTO = RAIZ_LAB05 / "dados/piloto/piloto.csv"
RQ3 = RAIZ_LAB05 / "dados/rq3_correcoes.csv"
BIBLIOTECAS = ("numpy", "pandas", "scipy", "statsmodels", "lifelines", "matplotlib", "seaborn")


def ler_estado(entrada, repeticoes, piloto):
    with entrada.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        linhas = list(leitor)
        if not linhas:
            raise ValueError("CSV de desempenho vazio.")
        if "status" not in leitor.fieldnames:
            print(f"Aviso: {LEGADO}")
        else:
            falhas = sorted({linha.get("execucao_id") or "(sem ID)" for linha in linhas
                             if (linha.get("status") or "").strip().lower() != "ok"})
            if falhas:
                raise ValueError("Execuções com erro ou status ausente: " + ", ".join(falhas))
    if repeticoes is None:
        # No piloto o plano é conhecido. Na coleta completa, o k informado é a referência.
        if piloto:
            repeticoes = 2
        else:
            try:
                repeticoes = max(int(linha["repeticao"]) for linha in linhas)
            except (KeyError, TypeError, ValueError) as erro:
                raise ValueError("Coluna repeticao ausente ou invalida; informe --repeticoes.") from erro
        if not piloto:
            print(f"Aviso: k inferido do CSV ({repeticoes}). Use --repeticoes para conferir o plano.")
    return linhas, repeticoes


def reportar_outliers(linhas):
    import pandas as pd

    dados = pd.DataFrame(linhas)
    for (tratamento, endpoint), grupo in dados.groupby(["tratamento", "endpoint"]):
        for metrica in METRICAS:
            valores = grupo[metrica].astype(float)
            q1, q3 = valores.quantile([0.25, 0.75])
            iqr = q3 - q1
            extremos = grupo.loc[(valores < q1 - 1.5 * iqr) | (valores > q3 + 1.5 * iqr)]
            for linha in extremos.itertuples(index=False):
                print(f"Aviso IQR: {tratamento}/{endpoint}, {linha.execucao_id}, "
                      f"{metrica}={getattr(linha, metrica)}. Observação mantida.")


def executar(script, argumentos):
    return subprocess.run(
        [sys.executable, str(Path(__file__).with_name(script + ".py")), *map(str, argumentos)],
        env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONHASHSEED": "0", "MPLBACKEND": "Agg"},
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def executar_etapa(script, argumentos, saida, entrada, repeticoes, piloto):
    antes = {p: p.stat().st_mtime_ns for p in saida.iterdir() if p.is_file()}
    if script == "validar_dados":
        linhas, k = ler_estado(entrada, repeticoes, piloto)
        argumentos = [*argumentos, "--repeticoes", k]
    processo = executar(script, argumentos)
    for mensagem in (processo.stdout, processo.stderr):
        if mensagem.strip():
            print(mensagem.rstrip())
    if processo.returncode == 0 and script == "validar_dados":
        reportar_outliers(linhas)
    arquivos = sorted(p.name for p in saida.iterdir()
                      if p.is_file() and p.stat().st_mtime_ns != antes.get(p))
    return processo.returncode, arquivos


def registrar(caminho, entradas, etapas):
    linhas = ["# Reprodução LAB05", "", f"- Data UTC: {datetime.now(timezone.utc).isoformat()}",
              f"- Python: {platform.python_version()}", "", "## Bibliotecas", ""]
    for biblioteca in BIBLIOTECAS:
        try:
            instalada = version(biblioteca)
        except PackageNotFoundError:
            instalada = "não instalada"
        linhas.append(f"- {biblioteca}: {instalada}")
    linhas += ["", "## Entradas", ""]
    for nome, entrada, sha in entradas:
        linhas.append(f"- {nome}: `{entrada}` · SHA-256: `{sha}`")
    linhas += ["", "## Etapas", "", "| Etapa | Resultado | Tempo | Arquivos |",
               "| --- | --- | ---: | --- |"]
    for script, estado, tempo, arquivos in etapas:
        linhas.append(f"| {script} | {estado} | {tempo:.2f} s | {', '.join(arquivos) or '—'} |")
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # evita erro de codificação no console cp1252 do Windows
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", type=Path)
    parser.add_argument("--saida", type=Path, default=RAIZ_LAB05 / "resultados")
    parser.add_argument("--rq3", type=Path, default=RQ3)
    parser.add_argument("--com-impacto", action="store_true")
    parser.add_argument("--parar-no-erro", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--repeticoes", type=int, help="k esperado por tratamento")
    args = parser.parse_args(argv)
    if args.repeticoes is not None and args.repeticoes < 1:
        parser.error("--repeticoes deve ser positivo")

    tem_brutos = BRUTOS.is_file()
    entrada = (args.entrada or (BRUTOS if tem_brutos else PILOTO)).resolve()
    rq3, saida = args.rq3.resolve(), args.saida.resolve()
    piloto = entrada.name == "piloto.csv" or "piloto" in entrada.parts
    if piloto:
        print(AVISO_PILOTO)
    saida.mkdir(parents=True, exist_ok=True)
    caminhos = {"Desempenho": entrada, "Correções (RQ3)": rq3,
                "Ambiente": entrada.with_name("ambiente_maquina.json")}
    poder = saida / "poder_k.csv"
    if poder.is_file():
        caminhos["Poder estatistico"] = poder
    plano = [
        ("validar_dados", ["--entrada", entrada]),
        ("analise_rq1_rq2", ["--entrada", entrada, "--saida", saida]),
        ("analise_rq3", ["--entrada", rq3, "--entrada-desempenho", entrada, "--saida", saida]),
        ("graficos", ["--entrada", entrada, "--entrada-rq3", rq3, "--saida", saida]),
    ]
    if args.com_impacto:
        from impacto import ARQ_DOCKER, ARQ_EVIDENCIAS

        caminhos.update({"Evidências PHP": ARQ_EVIDENCIAS, "Evidências Docker": ARQ_DOCKER})
        plano.append(("impacto", ["--entrada-rq3", rq3, "--saida", saida]))
    entradas = [(nome, caminho, assinatura(caminho)
                 if caminho.is_file() else "arquivo ausente") for nome, caminho in caminhos.items()]

    etapas = []
    bloqueada = False
    for script, argumentos in plano:
        if bloqueada:
            etapas.append((script, "não executada", 0, []))
            continue
        print(f"\nExecutando {script}...", flush=True)
        inicio = perf_counter()
        try:
            codigo, arquivos = executar_etapa(script, argumentos, saida, entrada, args.repeticoes, piloto)
        except (OSError, ValueError, KeyError, csv.Error) as erro:
            print(f"Erro em {script}: {erro}")
            codigo, arquivos = 1, []
        tempo = perf_counter() - inicio
        estado = "sucesso" if codigo == 0 else f"falha (código {codigo})"
        etapas.append((script, estado, tempo, arquivos))
        print(f"{script}: {estado} em {tempo:.2f} s. Arquivos: {', '.join(arquivos) or 'nenhum'}.")
        if codigo and script == "validar_dados":
            print("Validação bloqueante. Corrija os dados antes de reproduzir as análises.")
        bloqueada = bool(codigo and (args.parar_no_erro or script == "validar_dados"))

    print("\nResumo")
    for script, estado, tempo, _ in etapas:
        print(f"- {script}: {estado} ({tempo:.2f} s)")
    log = saida / "reproducao_log.md"
    registrar(log, entradas, etapas)
    print(f"Log: {log}")
    if not tem_brutos:
        print("Após definir o k final, rode a coleta a partir de LAB05:")
        print("  python scripts/executar_benchmarks.py --k <k-final>")
    return int(any(estado != "sucesso" for _, estado, _, _ in etapas))


if __name__ == "__main__":
    raise SystemExit(main())
