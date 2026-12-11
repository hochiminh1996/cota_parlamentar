"""Regras de análise sobre os gastos da cota parlamentar."""

from __future__ import annotations

import logging
import unicodedata

import pandas as pd

from .config import (
    AGRUPAMENTOS,
    COL_DEPUTADO,
    COL_PARTIDO,
    COL_VALOR,
    COLUNAS_OBRIGATORIAS,
)

logger = logging.getLogger(__name__)


def _normalizar_texto(texto: str) -> str:
    """Remove acentos, ignora maiúsculas/minúsculas e espaços nas pontas."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore")
    return sem_acento.decode("ascii").casefold().strip()


def _normalizar_coluna(serie: pd.Series) -> pd.Series:
    return serie.fillna("").astype(str).map(_normalizar_texto)


def preparar(df: pd.DataFrame) -> pd.DataFrame:
    """Valida as colunas e converte o valor líquido para número.

    Linhas com valor inválido são descartadas (e contabilizadas no log).
    """
    faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in df.columns]
    if faltando:
        raise ValueError(f"Colunas ausentes no arquivo: {', '.join(faltando)}")

    df = df.copy()
    df[COL_VALOR] = pd.to_numeric(df[COL_VALOR], errors="coerce")

    descartadas = int(df[COL_VALOR].isna().sum())
    if descartadas:
        logger.warning("%d linha(s) com valor inválido foram descartadas.", descartadas)

    return df.dropna(subset=[COL_VALOR])


def filtrar(
    df: pd.DataFrame,
    deputado: str | None = None,
    partido: str | None = None,
) -> pd.DataFrame:
    """Filtra por nome do deputado e/ou partido.

    - ``deputado``: busca parcial, sem diferenciar acentos nem maiúsculas
      (ex.: "joao" encontra "João Silva").
    - ``partido``: sigla exata, sem diferenciar maiúsculas (ex.: "pl" -> "PL").
    """
    if deputado:
        alvo = _normalizar_texto(deputado)
        nomes = _normalizar_coluna(df[COL_DEPUTADO])
        df = df[nomes.str.contains(alvo, regex=False)]
    if partido:
        siglas = _normalizar_coluna(df[COL_PARTIDO])
        df = df[siglas == _normalizar_texto(partido)]
    return df


def gastos_agrupados(
    df: pd.DataFrame,
    agrupar_por: str = "deputado",
    top: int | None = None,
    deputado: str | None = None,
    partido: str | None = None,
) -> pd.DataFrame:
    """Soma o valor líquido por deputado, partido ou UF (ordem decrescente).

    Os filtros ``deputado`` e ``partido`` são aplicados antes da soma.
    """
    if agrupar_por not in AGRUPAMENTOS:
        opcoes = ", ".join(AGRUPAMENTOS)
        raise ValueError(f"Agrupamento inválido: {agrupar_por!r}. Use: {opcoes}")

    base = filtrar(preparar(df), deputado=deputado, partido=partido)

    resultado = (
        base.groupby(AGRUPAMENTOS[agrupar_por])[COL_VALOR]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    return resultado.head(top) if top else resultado
