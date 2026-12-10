"""Regras de análise sobre os gastos da cota parlamentar."""

from __future__ import annotations

import logging

import pandas as pd

from .config import AGRUPAMENTOS, COL_VALOR, COLUNAS_OBRIGATORIAS

logger = logging.getLogger(__name__)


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


def gastos_agrupados(
    df: pd.DataFrame,
    agrupar_por: str = "deputado",
    top: int | None = None,
) -> pd.DataFrame:
    """Soma o valor líquido por deputado, partido ou UF (ordem decrescente)."""
    if agrupar_por not in AGRUPAMENTOS:
        opcoes = ", ".join(AGRUPAMENTOS)
        raise ValueError(f"Agrupamento inválido: {agrupar_por!r}. Use: {opcoes}")

    resultado = (
        preparar(df)
        .groupby(AGRUPAMENTOS[agrupar_por])[COL_VALOR]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    return resultado.head(top) if top else resultado
