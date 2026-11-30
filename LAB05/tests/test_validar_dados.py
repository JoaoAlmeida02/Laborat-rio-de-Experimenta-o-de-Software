"""Validação do CSV e diagnóstico das entradas da reprodução."""

import csv
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from executar_benchmarks import COLUNAS_CSV, ENDPOINTS_ORDEM, TRATAMENTOS, gerar_plano_execucoes
from reproduzir import ler_estado, reportar_outliers


@pytest.fixture
def csv_teste(tmp_path):
    entrada = tmp_path / "piloto.csv"
    entrada.with_name("ambiente_maquina.json").write_text('{"sintetico": true}', encoding="utf-8")

    def salvar(linhas, colunas=None):
        if colunas is None:
            colunas = COLUNAS_CSV + (["status"] if linhas and "status" in linhas[0] else [])
        with entrada.open("w", newline="", encoding="utf-8") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=colunas, extrasaction="ignore")
            escritor.writeheader()
            escritor.writerows(linhas)
        return entrada

    return salvar


def amostra(k=2):
    aleatorio = random.Random(42)
    return [
        dict(execucao_id=e.execucao_id, ordem=e.ordem, tratamento=e.tratamento,
             php_version=e.php_version, mitigacao=e.mitigacao, repeticao=e.repeticao,
             endpoint=endpoint, rps=100 + aleatorio.random(), p50_ms=10, p95_ms=15, p99_ms=20,
             taxa_erro=0, mem_php_media_mb=64, mem_php_pico_mb=70,
             timestamp_inicio="2026-01-01T10:00:00+00:00", timestamp_fim="2026-01-01T10:01:00+00:00")
        for e in gerar_plano_execucoes(list(TRATAMENTOS), k, 42)
        for endpoint in ENDPOINTS_ORDEM
    ]


def rodar_validador(entrada):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "validar_dados.py"), "--entrada", str(entrada), "--repeticoes", "2"],
        capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


def test_dados_limpos_e_legado(csv_teste, capsys):
    entrada = csv_teste(amostra())
    processo = rodar_validador(entrada)
    assert processo.returncode == 0, processo.stderr
    assert "8 execuções, 32 linhas, 0 problemas" in processo.stdout
    linhas, k = ler_estado(entrada, None, piloto=True)
    assert len(linhas) == 32 and k == 2
    assert "status desconhecido" in capsys.readouterr().out


@pytest.mark.parametrize(("coluna", "valor", "mensagem"), [
    ("php_version", "8.3.0", "versão PHP e mitigação divergentes"),
    ("mitigacao", 3, "versão PHP e mitigação divergentes"),
    ("p95_ms", 2, "p50 <= p95 <= p99"),
    ("taxa_erro", 0.5, "taxa de erro"),
])
def test_metricas_e_tratamento_invalidos(csv_teste, coluna, valor, mensagem):
    linhas = amostra()
    linhas[0][coluna] = valor
    processo = rodar_validador(csv_teste(linhas))
    assert processo.returncode != 0
    assert mensagem in processo.stdout


def test_repeticao_faltante(csv_teste):
    processo = rodar_validador(csv_teste(amostra()[:-4]))
    assert processo.returncode != 0
    assert "Tratamentos/repetições divergentes" in processo.stdout


def test_execucao_id_reutilizado(csv_teste):
    linhas = amostra()
    for linha in linhas[4:8]:
        linha["execucao_id"] = linhas[0]["execucao_id"]
    processo = rodar_validador(csv_teste(linhas))
    assert processo.returncode != 0
    assert "endpoints inválidos" in processo.stdout


def test_csv_vazio_ou_incompleto(csv_teste):
    vazio = csv_teste([])
    with pytest.raises(ValueError, match="CSV de desempenho vazio"):
        ler_estado(vazio, 2, piloto=True)
    incompleto = rodar_validador(csv_teste(amostra(), ["execucao_id"]))
    assert incompleto.returncode != 0
    assert "Colunas ausentes:" in incompleto.stderr


def test_execucao_com_erro_bloqueia(csv_teste):
    linhas = [dict(linha, status="ok") for linha in amostra()]
    linhas[0]["status"] = "erro"
    with pytest.raises(ValueError, match=linhas[0]["execucao_id"]):
        ler_estado(csv_teste(linhas), 2, piloto=True)


def test_outlier_reportado_e_mantido(csv_teste, capsys):
    linhas = amostra(5)
    grupo = [linha for linha in linhas if linha["tratamento"] == "T1" and linha["endpoint"] == "home"]
    for linha, rps in zip(grupo, [100, 101, 102, 103, 200]):
        linha["rps"] = rps
    entrada = csv_teste(linhas)
    dados, _ = ler_estado(entrada, 5, piloto=False)
    original = entrada.read_bytes()
    reportar_outliers(dados)
    mensagem = capsys.readouterr().out
    assert f'T1/home, {grupo[-1]["execucao_id"]}, rps=200' in mensagem
    assert len(dados) == 80 and entrada.read_bytes() == original


def test_reproduzir_ordem_e_codigo(csv_teste, tmp_path, monkeypatch, capsys):
    from types import SimpleNamespace

    import reproduzir

    entrada = csv_teste(amostra())
    chamadas = []

    def executar(script, argumentos):
        chamadas.append(script)
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(reproduzir, "executar", executar)
    args = ["--entrada", str(entrada), "--saida", str(tmp_path / "resultados")]
    assert reproduzir.main(args) == 0
    assert chamadas == ["validar_dados", "analise_rq1_rq2", "analise_rq3", "graficos"]
    assert "SHA-256" in (tmp_path / "resultados/reproducao_log.md").read_text(encoding="utf-8")
    chamadas.clear()
    csv_teste([dict(linha, status="erro") for linha in amostra()])
    assert reproduzir.main(args + ["--no-parar-no-erro"]) == 1
    assert chamadas == []
    assert "Validação bloqueante" in capsys.readouterr().out
