"""Testa onde o orquestrador salva os dados, para bater com o que a análise e o poder.py leem."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from executar_benchmarks import caminhos_de_saida  # noqa: E402


def test_piloto_vai_para_dados_piloto():
    pasta, csv = caminhos_de_saida(piloto=True, saida=None)
    assert (pasta, csv) == (RAIZ / "dados" / "piloto", RAIZ / "dados" / "piloto" / "piloto.csv")


def test_coleta_completa_vai_para_onde_a_analise_procura():
    pasta, csv = caminhos_de_saida(piloto=False, saida=None)
    assert csv == RAIZ / "dados" / "brutos" / "dados.csv"
    # o mesmo caminho que analise_rq1_rq2.detectar_entrada() procura primeiro
    assert csv.relative_to(RAIZ) == Path("dados") / "brutos" / "dados.csv"


def test_saida_informada_e_respeitada():
    pasta, csv = caminhos_de_saida(piloto=False, saida=Path("dados/piloto/smoke"))
    assert (pasta, csv) == (RAIZ / "dados" / "piloto" / "smoke", RAIZ / "dados" / "piloto" / "smoke" / "dados.csv")


def test_retomada_considera_so_execucoes_completas(tmp_path):
    from executar_benchmarks import execucoes_concluidas

    caminho = tmp_path / "dados.csv"
    assert execucoes_concluidas(caminho) == set()
    linhas = ["execucao_id"] + ["ord01_T1_rep01"] * 4 + ["ord02_T2_rep01"] * 3
    caminho.write_text(chr(10).join(linhas) + chr(10), encoding="utf-8")
    assert execucoes_concluidas(caminho) == {"ord01_T1_rep01"}
