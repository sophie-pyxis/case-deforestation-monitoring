[English](../../adr/0008-public-clip.md) | **Português**

# 0008: Incluir um pequeno recorte público

**Status:** aceita | **Arquiteta:** Sophie Pyxis

## Contexto

Um estudo que inventa a própria verdade pode errar de um jeito que ele não enxerga. Um número oficial, de fora, é uma conferência melhor.

## Decisão

Incluir 57 polígonos do PRODES, do INPE, de um quadro pequeno e do ano de 2024, com a área oficial de cada um. O INPE os publica sob CC BY-SA 4.0, que permite redistribuir com atribuição e a mesma licença. Ficam só um número novo, o dia da imagem e a área oficial.

## Opções recusadas

- Só dados sintéticos: nenhuma conferência externa.
- Uma área grande: mais dados, a mesma prova.
- Comparar os polígonos com cadastros de terras: apontaria propriedades identificáveis, o que este estudo não pode fazer.

## Consequências

- Nosso total é 694,58 ha e a soma oficial é 694,57 ha.
- O recorte tem licença própria, separada da licença MIT do código. Veja [data/README.pt-BR.md](../../../data/README.pt-BR.md).
- Os testes nunca baixam nada. `tools/fetch_prodes.py` repete o download para quem quiser conferir.

## Hora de mudar

O INPE muda a licença ou corrige os polígonos.

## Fontes

- INPE, *Citations and use licence*, TerraBrasilis. [Abrir](https://www.terrabrasilis.dpi.inpe.br/?p=1216)
- Assis, L. F. F. G. et al. (2019). TerraBrasilis: a spatial data analytics infrastructure for large-scale thematic mapping. *ISPRS International Journal of Geo-Information*, 8(11), 513. [Abrir](https://doi.org/10.3390/ijgi8110513)
