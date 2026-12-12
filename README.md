# Cota Parlamentar

Ferramenta em Python que baixa os dados abertos da **Cota para o Exercício da Atividade Parlamentar (CEAP)** da Câmara dos Deputados e calcula quanto cada deputado federal gastou, com busca por nome ou partido e opção de agrupar por deputado, partido ou estado.

Fonte dos dados: [Dados Abertos da Câmara dos Deputados](https://www.camara.leg.br/transparencia/gastos-parlamentares).

<p align="center">
  <img src="src/cota_parlamentar/icon.png" alt="Ícone do projeto" width="200">
</p>

## Objetivo

A cota parlamentar (CEAP) é uma verba pública, de valor expressivo, usada pelos deputados federais para custear despesas do mandato. Os dados são abertos, mas ficam em planilhas enormes que poucas pessoas conseguem abrir e interpretar.

Este projeto busca facilitar o acesso do cidadão a essa informação e apoiar o controle social sobre o uso do dinheiro público: com um comando simples, qualquer pessoa pode acompanhar e fiscalizar quanto o seu parlamentar, o seu partido, o seu estado ou a Câmara como um todo gastou com essa verba.

Ele também nasceu como estudo prático de análise de dados com Python, e serve para praticar boas práticas de organização de código: separação de responsabilidades, interface de linha de comando, cache de downloads e testes automatizados.

Os números refletem apenas o que foi declarado nos dados abertos da Câmara e não representam juízo sobre a regularidade dos gastos.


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

# Consultar um deputado pelo nome (ignora acentos e maiúsculas, aceita parte do nome)
cota-parlamentar --deputado "joao"

# Ranking de um partido
cota-parlamentar --partido PL --top 10

# Combinando nome e partido
cota-parlamentar --deputado "silva" --partido PT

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
| `--deputado NOME` | Filtra por nome do deputado (parcial, ignora acentos e maiúsculas) |
| `--partido SIGLA` | Filtra pela sigla do partido (ex.: PT, PL, MDB) |
| `--saida ARQUIVO` | Salva o resultado em CSV |
| `--cache-dir PASTA` | Pasta onde o arquivo baixado fica guardado (padrão: `data/`) |
| `--atualizar` | Ignora o cache e baixa novamente |
| `-v` | Mostra logs detalhados |

## Estrutura

```
src/cota_parlamentar/
├── config.py    # URL, colunas e agrupamentos
├── dados.py     # download (com cache) e leitura do CSV
├── analise.py   # limpeza, filtros e agregações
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
- A busca por nome usa o "nome parlamentar" do deputado (como aparece nos dados da Câmara), que nem sempre é o nome civil completo.
- O filtro de partido exige a sigla exata (ex.: `PL` não encontra `PLP`).
