[English](../../adr/0004-published-projection-code.md) | **Português**

# 0004: Usar um código de projeção publicado e conferir o lugar

**Status:** aceita, muda a projeção da [0001](0001-equal-area-projection.md) | **Arquiteta:** Sophie Pyxis

## Contexto

A versão 1 escrevia a projeção como um texto sem datum. Dois erros passavam em silêncio. Um mapa no antigo SAD69 não era levado ao sistema novo, e 48,7 ha de uma clareira iam para o município errado. Um arquivo com a latitude primeiro dava uma tabela vazia, sem erro.

## Decisão

Usar o EPSG:10857, o Albers publicado para o Brasil. Recusar conversões de datum aproximadas. Recusar qualquer forma fora dos limites publicados desse código. Acrescentar pontos às bordas longas antes de projetar, porque uma divisa ao longo de um paralelo é uma curva.

## Opções recusadas

- Manter o texto próprio e incluir o datum: correto, mas ninguém consegue consultar.
- Trocar os eixos sozinho quando a forma cai fora do Brasil: cômodo, e um palpite.
- Aceitar formas que cruzam o meridiano de 180 graus: desnecessário, porque o Brasil está longe dele. A mesma conferência as recusa.

## Consequências

- Nenhuma longitude do Brasil é também uma de suas latitudes, então eixos trocados sempre são pegos.
- O serviço público que fornece nosso recorte envia a latitude primeiro. Lidos sem conferência, seus 694,57 ha viram 404,36 ha.

## Hora de mudar

É preciso medir dados do mar ou de um país vizinho. Os limites deste código cobrem o Brasil em terra.

## Fontes

- EPSG:10857, *SIRGAS 2000 / Brazil Albers*. EPSG Geodetic Parameter Dataset. [Abrir](https://epsg.org/crs_10857/SIRGAS-2000-Brazil-Albers.html)
- PROJ documentation, *Glossary: ballpark transformation*. [Abrir](https://proj.org/en/stable/glossary.html)
- Snyder, J. P. (1987). *Map projections: a working manual*. US Geological Survey Professional Paper 1395. [Abrir](https://doi.org/10.3133/pp1395)
