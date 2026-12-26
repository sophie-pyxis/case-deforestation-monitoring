[English](../../adr/0002-cut-then-measure.md) | **Português**

# 0002: Recortar na divisa e só depois medir

**Status:** aceita | **Arquiteta:** Sophie Pyxis

## Contexto

Um alerta que cruza a divisa toca dois municípios. Medido antes do recorte, cada um recebe o alerta inteiro. Neste estudo isso soma 24,8% à referência.

## Decisão

Unir os alertas, recortar por lugar e medir os pedaços. Medir à parte a área fora de todos os lugares. Os três números precisam bater com o todo.

## Opções recusadas

- Dar o alerta ao município do seu centro: rápido, e injusto com o vizinho.
- Calcular a parte de fora como resto: aí a conferência é sempre verdadeira e não acha nada.

## Consequências

- Os totais sempre fecham, ou não há total.
- A união era o passo mais lento. Partes pequenas e um índice espacial fizeram 6.000 alertas levar menos de 2 segundos; a versão 1 precisava de uns 30 (Apple M4, dezembro de 2026).

## Hora de mudar

Uma execução não cabe mais na memória. Então divida por célula de grade, e feche cada célula e a soma.

## Fontes

- Olofsson, P. et al. (2014). Good practices for estimating area and assessing accuracy of land change. *Remote Sensing of Environment*, 148. [Abrir](https://doi.org/10.1016/j.rse.2014.02.015)
