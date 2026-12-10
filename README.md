# Cota Parlamentar

Ferramenta em Python que baixa os dados abertos da **Cota para o Exercício da Atividade Parlamentar (CEAP)** da Câmara dos Deputados e calcula quanto cada deputado federal gastou, com opção de agrupar por partido ou por estado.

Fonte dos dados: [Dados Abertos da Câmara dos Deputados](https://www.camara.leg.br/transparencia/gastos-parlamentares).

## Instalação

```bash
git clone https://github.com/hochiminh1996/cota-parlamentar.git
cd cota-parlamentar
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .
```

## Uso

```bash
# Gastos por deputado no ano atual
cota-parlamentar

# 10 deputados que mais gastaram em 2025
cota-parlamentar --ano 2025 --top 10

# Gastos por partido, salvando em CSV
cota-parlamentar --agrupar partido --saida output/por_partido.csv

# Gastos por estado, forçando novo download
cota-parlamentar --agrupar uf --atualizar
```

Também funciona com `python -m cota_parlamentar`.

| Opção | Descrição |
| --- | --- |
| `--ano` | Ano de referência (padrão: ano atual) |
| `--agrupar` | `deputado`, `partido` ou `uf` (padrão: `deputado`) |
| `--top N` | Exibe apenas os N maiores gastos |
| `--saida ARQUIVO` | Salva o resultado em CSV |
| `--cache-dir PASTA` | Pasta onde o arquivo baixado fica guardado (padrão: `data/`) |
| `--atualizar` | Ignora o cache e baixa novamente |
| `-v` | Mostra logs detalhados |

## Estrutura

```
src/cota_parlamentar/
├── config.py    # URL, colunas e agrupamentos
├── dados.py     # download (com cache) e leitura do CSV
├── analise.py   # limpeza e agregações
└── cli.py       # linha de comando
tests/           # testes com pytest
notebooks/       # versão exploratória original
```

## Testes

```bash
pip install -e ".[dev]"
pytest
```

## Observações

- O valor analisado é a coluna `vlrLiquido` (valor líquido da despesa).
- Linhas com valor inválido são descartadas, e a quantidade aparece no log com `-v`.
