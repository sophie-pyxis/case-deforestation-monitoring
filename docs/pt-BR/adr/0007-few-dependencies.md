[English](../../adr/0007-few-dependencies.md) | **Português**

# 0007: Três bibliotecas, e nenhum banco espacial

**Status:** aceita | **Arquiteta:** Sophie Pyxis

## Contexto

A versão 1 precisava de GeoPandas, pandas, Shapely, pyproj e NumPy. DuckDB Spatial, H3 e GeoParquet são populares neste tipo de trabalho. Cada um foi medido com `uv run tools/alternatives.py`.

## Decisão

Usar Shapely, pyproj e NumPy. Ler GeoJSON com a biblioteca padrão.

## Opções recusadas

- **DuckDB Spatial:** a extensão não vem no pacote Python. Ela é baixada na execução, o que quebra a promessa de testes sem internet. Aqui os dados cabem na memória.
- **H3 para medir:** hexágonos seguem mal a borda. A mesma área fica em -13,60% na resolução 8, +4,24% na 9, +0,22% na 10 e +0,90% na 11. H3 serve para agrupar, não para uma área legal.
- **GeoParquet:** os alertas ocupam 32 KB em vez de 103 KB. O pyarrow ocupa 134 MB. É uma boa troca para milhões de linhas, e ruim aqui.
- **GeoPandas:** cômodo, mas escondeu dois defeitos da versão 1, porque linhas sem mês ou sem forma eram descartadas em silêncio.

## Consequências

- Há wheels para Python 3.12 e 3.15 em Linux, Windows e macOS (o pyproj pede macOS 14 ou mais novo).
- Quem conhece GeoPandas precisa aprender algumas funções do Shapely.

## Hora de mudar

A entrada chega a milhões de polígonos, ou várias pessoas perguntam em SQL. Então GeoParquet e um banco espacial se pagam.

## Fontes

- DuckDB documentation, *Spatial extension*. [Abrir](https://duckdb.org/docs/2.0/core_extensions/spatial/overview.html)
- H3 documentation, *Tables of cell statistics across resolutions*. [Abrir](https://h3geo.org/docs/core-library/restable)
- *GeoParquet specification*, version 1.1.0. [Abrir](https://geoparquet.org/releases/v1.1.0/)
