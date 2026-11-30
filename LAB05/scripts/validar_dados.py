"""Valida a estrutura e as métricas do CSV produzido pelo benchmark LAB05."""

import argparse
import csv
import json
import math
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from executar_benchmarks import COLUNAS_CSV, ENDPOINTS_ORDEM, TRATAMENTOS


def validar(entrada: Path, repeticoes: int, max_taxa_erro: float) -> tuple[int, int, list[str]]:
    erros = []
    execucoes = defaultdict(list)
    with entrada.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        ausentes = set(COLUNAS_CSV) - set(leitor.fieldnames or ())
        if ausentes:
            raise ValueError(f"Colunas ausentes: {', '.join(sorted(ausentes))}")
        for numero, linha in enumerate(leitor, start=2):
            execucoes[linha["execucao_id"]].append(linha)
            try:
                validar_linha(linha, max_taxa_erro)
            except (ValueError, TypeError) as exc:
                erros.append(f"Linha {numero}: {exc}")

    pares = Counter()
    ordens = Counter()
    comuns = [
        coluna for coluna in COLUNAS_CSV
        if coluna not in {"endpoint", "rps", "p50_ms", "p95_ms", "p99_ms", "taxa_erro"}
    ]
    for identificador, linhas in execucoes.items():
        primeira = linhas[0]
        endpoints = Counter(linha["endpoint"] for linha in linhas)
        if endpoints != Counter(ENDPOINTS_ORDEM):
            erros.append(f"{identificador}: endpoints inválidos: {dict(endpoints)}")
        if any(linha[coluna] != primeira[coluna] for linha in linhas for coluna in comuns):
            erros.append(f"{identificador}: metadados inconsistentes entre endpoints")
        try:
            pares[primeira["tratamento"], int(primeira["repeticao"])] += 1
            ordens[int(primeira["ordem"])] += 1
        except (ValueError, TypeError):
            continue

    esperados = Counter((tratamento, rep) for tratamento in TRATAMENTOS
                        for rep in range(1, repeticoes + 1))
    if pares != esperados:
        erros.append(f"Tratamentos/repetições divergentes: {dict(pares)}")
    if ordens != Counter(range(1, len(esperados) + 1)):
        erros.append(f"Ordens de execução divergentes: {dict(ordens)}")

    metadados = entrada.with_name("ambiente_maquina.json")
    try:
        ambiente = json.loads(metadados.read_text(encoding="utf-8"))
        if not isinstance(ambiente, dict) or not ambiente:
            raise ValueError("esperado um objeto JSON preenchido")
    except (OSError, ValueError) as exc:
        erros.append(f"{metadados}: {exc}")

    return len(execucoes), sum(map(len, execucoes.values())), erros


def validar_linha(linha: dict, max_taxa_erro: float) -> None:
    if not linha["execucao_id"] or not linha["execucao_id"].strip():
        raise ValueError("execucao_id vazio")
    tratamento = TRATAMENTOS.get(linha["tratamento"])
    if tratamento is None or (
        linha["php_version"], linha["mitigacao"]
    ) != (tratamento["php_version"], str(tratamento["mitigacao"])):
        raise ValueError("tratamento, versão PHP e mitigação divergentes")

    positivas = ("rps", "p50_ms", "p95_ms", "p99_ms", "mem_php_media_mb", "mem_php_pico_mb")
    metricas = {nome: float(linha[nome]) for nome in (*positivas, "taxa_erro")}
    if not all(math.isfinite(valor) for valor in metricas.values()):
        raise ValueError("métrica não finita")
    if any(metricas[nome] <= 0 for nome in positivas):
        raise ValueError("vazão, latência e memória devem ser positivas")
    if not metricas["p50_ms"] <= metricas["p95_ms"] <= metricas["p99_ms"]:
        raise ValueError("esperado p50 <= p95 <= p99")
    if metricas["mem_php_media_mb"] > metricas["mem_php_pico_mb"]:
        raise ValueError("memória média acima do pico")
    if not 0 <= metricas["taxa_erro"] <= max_taxa_erro:
        raise ValueError(f"taxa de erro {metricas['taxa_erro']:.2%} fora de 0–{max_taxa_erro:.2%}")
    inicio = datetime.fromisoformat(linha["timestamp_inicio"])
    fim = datetime.fromisoformat(linha["timestamp_fim"])
    if inicio >= fim:
        raise ValueError("timestamp_fim precisa ser posterior a timestamp_inicio")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", type=Path, required=True)
    parser.add_argument("--repeticoes", type=int, default=2, help="Repetições por tratamento")
    parser.add_argument("--max-taxa-erro", type=float, default=0.01, help="Fração máxima de erros (padrão: 0,01)")
    args = parser.parse_args()
    if args.repeticoes < 1 or not 0 <= args.max_taxa_erro <= 1:
        parser.error("Informe repetições positivas e uma fração de erro entre 0 e 1.")

    try:
        execucoes, linhas, erros = validar(args.entrada, args.repeticoes, args.max_taxa_erro)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"Erro ao validar {args.entrada}: {exc}\n")
    print(f"{execucoes} execuções, {linhas} linhas, {len(erros)} problemas.")
    for erro in erros:
        print(f"- {erro}")
    return int(bool(erros))


if __name__ == "__main__":
    raise SystemExit(main())
