"""Download e leitura dos dados abertos da Câmara dos Deputados."""

from __future__ import annotations

import io
import logging
import zipfile
from pathlib import Path

import pandas as pd
import requests

from .config import HEADERS, TIMEOUT_SEGUNDOS, URL_COTAS

logger = logging.getLogger(__name__)


class ErroDeDados(Exception):
    """Falha ao baixar ou interpretar os dados da cota parlamentar."""


def baixar_zip(
    ano: int,
    cache_dir: Path | None = None,
    atualizar: bool = False,
) -> bytes:
    """Retorna o conteúdo do .zip de um ano, usando cache local quando existir."""
    caminho_cache = Path(cache_dir) / f"Ano-{ano}.csv.zip" if cache_dir else None

    if caminho_cache and caminho_cache.exists() and not atualizar:
        logger.info("Usando arquivo em cache: %s", caminho_cache)
        return caminho_cache.read_bytes()

    url = URL_COTAS.format(ano=ano)
    logger.info("Baixando %s", url)
    try:
        resposta = requests.get(url, headers=HEADERS, timeout=TIMEOUT_SEGUNDOS)
        resposta.raise_for_status()
    except requests.RequestException as exc:
        raise ErroDeDados(f"Não foi possível baixar os dados de {ano}: {exc}") from exc

    if caminho_cache:
        caminho_cache.parent.mkdir(parents=True, exist_ok=True)
        caminho_cache.write_bytes(resposta.content)
        logger.info("Arquivo salvo em cache: %s", caminho_cache)

    return resposta.content


def ler_csv_do_zip(conteudo: bytes) -> pd.DataFrame:
    """Lê o primeiro arquivo do .zip como CSV e devolve um DataFrame."""
    try:
        with zipfile.ZipFile(io.BytesIO(conteudo)) as zf:
            nome_arquivo = zf.namelist()[0]
            logger.info("Lendo arquivo: %s", nome_arquivo)
            with zf.open(nome_arquivo) as csv_file:
                df = pd.read_csv(
                    csv_file, sep=";", encoding="utf-8-sig", low_memory=False
                )
    except (zipfile.BadZipFile, IndexError) as exc:
        raise ErroDeDados("O arquivo baixado não é um .zip válido.") from exc

    df.columns = df.columns.str.strip().str.replace('"', "", regex=False)
    return df


def carregar_gastos(
    ano: int,
    cache_dir: Path | None = None,
    atualizar: bool = False,
) -> pd.DataFrame:
    """Baixa (ou lê do cache) e carrega os gastos de um ano."""
    return ler_csv_do_zip(baixar_zip(ano, cache_dir, atualizar))
