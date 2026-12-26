[English](README.md) | **Português**

# Dados públicos nesta pasta

`prodes_clip.geojson` é um pequeno extrato adaptado de dados públicos. Ele **não** está sob a licença MIT do código.

| Pergunta | Resposta |
|---|---|
| O que é? | 57 polígonos de corte raso anual, ano 2024 |
| Quem fez? | INPE, Instituto Nacional de Pesquisas Espaciais: PRODES, do programa de monitoramento dos biomas brasileiros |
| De onde vem? | TerraBrasilis, camada `prodes-legal-amz:yearly_deforestation` |
| Quando foi obtido? | 26 de dezembro de 2026 (UTC) |
| Qual licença? | [Creative Commons Atribuição-CompartilhaIgual 4.0 Internacional](https://creativecommons.org/licenses/by-sa/4.0/deed.pt-br), como diz a [página de licença do TerraBrasilis](https://www.terrabrasilis.dpi.inpe.br/?p=1216), conferida em 26 de dezembro de 2026 |
| O que mudou? | Ficaram só o dia da imagem e a área oficial; os ids são novos; a longitude vem primeiro; as coordenadas têm 7 casas decimais |

A consulta, que `tools/fetch_prodes.py` repete:

```text
https://terrabrasilis.dpi.inpe.br/geoserver/ows?service=WFS&version=2.0.0&request=GetFeature
  &typeNames=prodes-legal-amz:yearly_deforestation&outputFormat=csv
  &CQL_FILTER=year=2024 AND BBOX(geom,-7.5,-55.2,-7.3,-55.0)
```

Se você compartilhar uma versão alterada deste arquivo, mantenha a atribuição e a mesma licença.

Os polígonos mostram onde a floresta foi derrubada. Eles não mostram quem derrubou nem se era permitido, e este repositório não os compara com nenhum cadastro de propriedades. O INPE não endossa este estudo.
