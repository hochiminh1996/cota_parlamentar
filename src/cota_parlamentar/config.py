"""Constantes e configurações do projeto."""

from __future__ import annotations

URL_COTAS = "https://www.camara.leg.br/cotas/Ano-{ano}.csv.zip"
TIMEOUT_SEGUNDOS = 120
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# Colunas do CSV da Câmara usadas na análise
COL_DEPUTADO = "txNomeParlamentar"
COL_PARTIDO = "sgPartido"
COL_UF = "sgUF"
COL_VALOR = "vlrLiquido"

COLUNAS_OBRIGATORIAS = (COL_DEPUTADO, COL_PARTIDO, COL_UF, COL_VALOR)

# Opções de agrupamento disponíveis na linha de comando
AGRUPAMENTOS: dict[str, list[str]] = {
    "deputado": [COL_DEPUTADO, COL_PARTIDO, COL_UF],
    "partido": [COL_PARTIDO],
    "uf": [COL_UF],
}
