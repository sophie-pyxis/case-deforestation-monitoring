**English** | [Português](README.pt-BR.md)

# Public data in this folder

`prodes_clip.geojson` is a small adapted extract of public data. It is **not** under the MIT licence of the code.

| Question | Answer |
|---|---|
| What is it? | 57 polygons of yearly clear cuts, year 2024 |
| Who made it? | INPE, Instituto Nacional de Pesquisas Espaciais: PRODES, the Brazilian biomes monitoring programme |
| Where does it come from? | TerraBrasilis, layer `prodes-legal-amz:yearly_deforestation` |
| When was it taken? | 26 December 2026 (UTC) |
| Which licence? | [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/), as stated on the [licence page of TerraBrasilis](https://www.terrabrasilis.dpi.inpe.br/?p=1216), checked on 26 December 2026 |
| What was changed? | Only the image day and the official area were kept; ids are new; axes are longitude first; coordinates have 7 decimals |

The query, which `tools/fetch_prodes.py` repeats:

```text
https://terrabrasilis.dpi.inpe.br/geoserver/ows?service=WFS&version=2.0.0&request=GetFeature
  &typeNames=prodes-legal-amz:yearly_deforestation&outputFormat=csv
  &CQL_FILTER=year=2024 AND BBOX(geom,-7.5,-55.2,-7.3,-55.0)
```

If you share a changed version of this file, keep the attribution and the same licence.

The polygons show where forest was cleared. They do not show who did it or whether it was allowed, and this repository does not compare them with any register of properties. INPE does not endorse this study.
