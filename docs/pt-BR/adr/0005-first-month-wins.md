[English](../../adr/0005-first-month-wins.md) | **Português**

# 0005: Dar cada hectare ao seu primeiro mês

**Status:** aceita | **Arquiteta:** Sophie Pyxis

## Contexto

Dois meses podem relatar a mesma área. A versão 1 unia alertas só dentro do mês, e um lugar visto em dois meses aparecia no ranking com 200% do próprio território. O README citava isso como limite.

## Decisão

Percorrer os meses em ordem. Área que um mês anterior já relatou não é nova. Assim os meses podem ser somados.

## Opções recusadas

- Contar por mês e avisar quem lê: o aviso some na primeira cópia da tabela.
- Dar o hectare ao último mês: cada imagem nova mudaria o passado.

## Consequências

- Um alerta atrasado entra no mês em que foi visto, não no mês do corte. Neste estudo, 33,1% da área vista cai em um mês posterior.
- Um mês depende dos anteriores; uma correção em agosto exige nova execução a partir de agosto.

## Hora de mudar

É preciso contar rebrota e segundo corte. Então a unidade é um evento, e não um hectare.

## Fontes

- Diniz, C. G. et al. (2015). DETER-B: the new Amazon near real-time deforestation detection system. *IEEE JSTARS*, 8(7). [Abrir](https://doi.org/10.1109/JSTARS.2015.2437075)
