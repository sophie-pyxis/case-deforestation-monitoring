**English** | [Português](../pt-BR/adr/0008-public-clip.md)

# 0008: Include a small public clip

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

A study that invents its own truth can be wrong in a way that it cannot see. An official number from outside is a better check.

## Decision

Include 57 PRODES polygons from INPE for one small box and the year 2024, with the official area of each. INPE publishes them under CC BY-SA 4.0, which allows redistribution with attribution and the same licence. Only a new number, the image day and the official area are kept.

## Options refused

- Only synthetic data: no outside check.
- A large area: more data, the same proof.
- Compare the polygons with land registries: it would point at identifiable properties, which this study must not do.

## Consequences

- Our total is 694.58 ha and the official sum is 694.57 ha.
- The clip has its own licence, apart from the MIT licence of the code. See [data/README.md](../../data/README.md).
- Tests never download anything. `tools/fetch_prodes.py` repeats the download for people who want to verify it.

## Time to change

INPE changes the licence or corrects the polygons.

## Sources

- INPE, *Citations and use licence*, TerraBrasilis. [Link](https://www.terrabrasilis.dpi.inpe.br/?p=1216)
- Assis, L. F. F. G. et al. (2019). TerraBrasilis: a spatial data analytics infrastructure for large-scale thematic mapping. *ISPRS International Journal of Geo-Information*, 8(11), 513. [Link](https://doi.org/10.3390/ijgi8110513)
