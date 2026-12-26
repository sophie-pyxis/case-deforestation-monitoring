[English](../../adr/0003-refuse-unknown-crs.md) | **Português**

# 0003: Recusar camada sem sistema de coordenadas

**Status:** aceita | **Arquiteta:** Sophie Pyxis

## Contexto

Chegam arquivos sem sistema de coordenadas, e é tentador supor um.

## Decisão

Gerar um erro e perguntar à fonte. Uma exceção não é palpite: um GeoJSON sem a entrada `crs` está em WGS 84, porque o padrão diz isso.

## Opções recusadas

- Supor WGS 84 em qualquer formato: muitas vezes certo, e invisível quando errado.

## Consequências

- As cargas param mais nas primeiras semanas, e a fonte é corrigida.
- Duas camadas com sistemas diferentes também são recusadas; o programa não escolhe por quem lê.

## Hora de mudar

Um fornecedor assina um contrato que fixa o sistema. Então o contrato, e não o arquivo, dá a resposta.

## Fontes

- Butler, H. et al. (2016). *The GeoJSON format*, RFC 7946. IETF. [Abrir](https://www.rfc-editor.org/rfc/rfc7946.html)
