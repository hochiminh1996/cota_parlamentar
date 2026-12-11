"""Interface de linha de comando."""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import date
from pathlib import Path

import pandas as pd

from . import __version__
from .analise import gastos_agrupados
from .config import AGRUPAMENTOS, COL_VALOR
from .dados import ErroDeDados, carregar_gastos


def formatar_reais(valor: float) -> str:
    """Formata no padrão brasileiro: R$ 1.234,56."""
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cota-parlamentar",
        description="Gastos da cota parlamentar (CEAP) dos deputados federais.",
    )
    parser.add_argument(
        "--ano", type=int, default=date.today().year, help="Ano (padrão: ano atual)"
    )
    parser.add_argument(
        "--agrupar",
        choices=list(AGRUPAMENTOS),
        default="deputado",
        help="Critério de agrupamento (padrão: deputado)",
    )
    parser.add_argument("--top", type=int, help="Mostrar apenas os N maiores gastos")
    parser.add_argument(
        "--deputado",
        help="Filtrar por nome do deputado (parcial, ignora acentos e maiúsculas)",
    )
    parser.add_argument(
        "--partido", help="Filtrar por sigla do partido (ex.: PT, PL, MDB)"
    )
    parser.add_argument("--saida", type=Path, help="Salvar resultado em CSV")
    parser.add_argument(
        "--cache-dir", type=Path, default=Path("data"), help="Pasta de cache dos downloads"
    )
    parser.add_argument(
        "--atualizar", action="store_true", help="Ignorar cache e baixar novamente"
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Mais detalhes")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = criar_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

    try:
        df = carregar_gastos(args.ano, args.cache_dir, args.atualizar)
        resultado = gastos_agrupados(
            df, args.agrupar, args.top, args.deputado, args.partido
        )
    except (ErroDeDados, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    if resultado.empty:
        print("Nenhum resultado para os filtros informados.", file=sys.stderr)
        return 0

    if args.saida:
        args.saida.parent.mkdir(parents=True, exist_ok=True)
        resultado.to_csv(
            args.saida, index=False, sep=";", decimal=",", encoding="utf-8-sig"
        )
        print(f"Resultado salvo em {args.saida}")

    exibicao = resultado.copy()
    exibicao[COL_VALOR] = exibicao[COL_VALOR].map(formatar_reais)
    with pd.option_context("display.max_rows", None, "display.width", 120):
        print(exibicao.to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
