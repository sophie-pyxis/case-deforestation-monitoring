[English](../../adr/0001-equal-area-projection.md) | **Português**

# 0001: Medir em uma projeção de área equivalente

**Status:** aceita; a projeção exata foi trocada pela [0004](0004-published-projection-code.md) | **Arquiteta:** Sophie Pyxis

## Contexto

O Brasil é largo. Um fuso UTM serve a seis graus de longitude, e o país tem quase quarenta. Longe do seu fuso, o UTM 22 soma até 17% a uma área. O Web Mercator soma 42% no extremo sul.

## Decisão

Projetar para uma área equivalente do Brasil antes de medir, e comparar o total com a área no elipsoide.

## Opções recusadas

- Um fuso UTM para tudo: simples, e errado nas bordas.
- Um fuso por município: exato o bastante, mas todo cruzamento exige dois sistemas.
- Graus quadrados vezes uma constante: nenhuma projeção para explicar, e um erro que cresce com a latitude.

## Consequências

- As áreas concordam com o elipsoide. A execução para quando a diferença passa de 0,01%.
- As formas ficam diferentes no mapa, então outra projeção é melhor para desenhar.

## Hora de mudar

O trabalho cobre outro país, ou alguém precisa de distâncias e ângulos além de áreas.

## Fontes

- Snyder, J. P. (1987). *Map projections: a working manual*. US Geological Survey Professional Paper 1395. [Abrir](https://doi.org/10.3133/pp1395)
- Karney, C. F. F. (2013). Algorithms for geodesics. *Journal of Geodesy*, 87(1). [Abrir](https://doi.org/10.1007/s00190-012-0578-z)
