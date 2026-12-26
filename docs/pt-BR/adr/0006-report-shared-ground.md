[English](../../adr/0006-report-shared-ground.md) | **Português**

# 0006: Informar a área comum em vez de parar

**Status:** aceita | **Arquiteta:** Sophie Pyxis

## Contexto

Cadastros de propriedades têm declarações sobrepostas. A versão 1 parava com erro de fechamento quando dois lugares se sobrepunham, e não dava saída a quem lia.

## Decisão

Contar a área uma vez no total. Dar aos dois lugares na tabela, e informar a diferença como `shared`.

## Opções recusadas

- Dividir ao meio: parece justo, e inventa uma divisa.
- Dar ao primeiro lugar do arquivo: a ordem do arquivo decidiria.
- Parar: certo para municípios, inútil para cadastros.

## Consequências

- As linhas podem somar mais que o total. O relatório diz quanto: 39,9 ha neste estudo.
- Quem precisa de uma partição exata confere se `shared` é zero.

## Hora de mudar

Uma autoridade decide qual declaração vale. Então muda a entrada, não a regra.

## Fontes

- ISO/IEC/IEEE 42010 site do grupo de trabalho, sobre partes interessadas e preocupações. [Abrir](http://www.iso-architecture.org/42010/)
