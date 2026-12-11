import io
import zipfile

import pandas as pd
import pytest

from cota_parlamentar.analise import gastos_agrupados, preparar
from cota_parlamentar.cli import formatar_reais
from cota_parlamentar.dados import ErroDeDados, ler_csv_do_zip


@pytest.fixture
def df():
    return pd.DataFrame(
        {
            "txNomeParlamentar": ["Ana", "Ana", "Bruno", "Carla", "Carla"],
            "sgPartido": ["AAA", "AAA", "BBB", "AAA", "AAA"],
            "sgUF": ["SP", "SP", "RJ", "MG", "MG"],
            "vlrLiquido": ["100.50", "50", "300", "invalido", "20"],
        }
    )


def test_preparar_descarta_valores_invalidos(df):
    assert len(preparar(df)) == 4


def test_preparar_exige_colunas(df):
    with pytest.raises(ValueError, match="Colunas ausentes"):
        preparar(df.drop(columns=["sgUF"]))


def test_gastos_por_deputado_ordenado(df):
    r = gastos_agrupados(df, "deputado")
    assert list(r["txNomeParlamentar"]) == ["Bruno", "Ana", "Carla"]
    assert r.loc[r["txNomeParlamentar"] == "Ana", "vlrLiquido"].iloc[0] == 150.5


def test_gastos_por_partido_e_top(df):
    r = gastos_agrupados(df, "partido", top=1)
    assert len(r) == 1
    assert r.iloc[0]["sgPartido"] == "BBB"


def test_agrupamento_invalido(df):
    with pytest.raises(ValueError, match="Agrupamento inválido"):
        gastos_agrupados(df, "cidade")


def test_ler_csv_do_zip_limpa_colunas():
    csv = '"txNomeParlamentar";"vlrLiquido"\nAna;10\n'.encode("utf-8-sig")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        zf.writestr("Ano-2026.csv", csv)
    r = ler_csv_do_zip(buffer.getvalue())
    assert list(r.columns) == ["txNomeParlamentar", "vlrLiquido"]


def test_zip_invalido():
    with pytest.raises(ErroDeDados):
        ler_csv_do_zip(b"nao e um zip")


def test_formatar_reais():
    assert formatar_reais(1234567.8) == "R$ 1.234.567,80"


@pytest.fixture
def df_filtros():
    return pd.DataFrame(
        {
            "txNomeParlamentar": ["João Silva", "João Silva", "Maria Souza", "Joana Lima"],
            "sgPartido": ["PT", "PT", "PL", "PLP"],
            "sgUF": ["SP", "SP", "RJ", "MG"],
            "vlrLiquido": [10, 20, 100, 5],
        }
    )


def test_filtro_por_nome_ignora_acento_e_maiuscula(df_filtros):
    r = gastos_agrupados(df_filtros, deputado="joao silva")
    assert list(r["txNomeParlamentar"]) == ["João Silva"]
    assert r.iloc[0]["vlrLiquido"] == 30


def test_filtro_por_nome_parcial(df_filtros):
    r = gastos_agrupados(df_filtros, deputado="joa")
    assert set(r["txNomeParlamentar"]) == {"João Silva", "Joana Lima"}


def test_filtro_por_partido_e_exato(df_filtros):
    r = gastos_agrupados(df_filtros, partido="pl")
    assert list(r["txNomeParlamentar"]) == ["Maria Souza"]


def test_filtro_nome_e_partido_juntos(df_filtros):
    r = gastos_agrupados(df_filtros, deputado="joa", partido="PLP")
    assert list(r["txNomeParlamentar"]) == ["Joana Lima"]


def test_filtro_sem_resultado(df_filtros):
    assert gastos_agrupados(df_filtros, deputado="inexistente").empty
