**English** | [Português](../pt-BR/adr/0004-published-projection-code.md)

# 0004: Use a published projection code and check the location

**Status:** accepted, changes the projection of [0001](0001-equal-area-projection.md) | **Architect:** Sophie Pyxis

## Context

Version 1 wrote its projection as a text without a datum. Two mistakes passed in silence. A map in the old SAD69 system was not moved to the new system, so 48.7 ha of one clearing went to the wrong municipality. A file with latitude first gave an empty table and no error.

## Decision

Use EPSG:10857, the published Albers projection for Brazil. Refuse approximate datum moves. Refuse any shape outside the published limits of that code. Add points to long edges before projecting, because a border along a parallel is a curve.

## Options refused

- Keep the private text and add the datum: correct, but nobody can look it up.
- Swap the axes automatically when a shape is outside Brazil: comfortable, and a guess.
- Support shapes across the 180 degree meridian: needless here, because Brazil is far from it. They are refused by the same check.

## Consequences

- No longitude of Brazil is also one of its latitudes, so swapped axes always fail the check.
- The public service that supplies our clip sends latitude first. Read without a check, its 694.57 ha become 404.36 ha.

## Time to change

Data from the sea or from a neighbour country must be measured. The limits of this code cover Brazil on land.

## Sources

- EPSG:10857, *SIRGAS 2000 / Brazil Albers*. EPSG Geodetic Parameter Dataset. [Link](https://epsg.org/crs_10857/SIRGAS-2000-Brazil-Albers.html)
- PROJ documentation, *Glossary: ballpark transformation*. [Link](https://proj.org/en/stable/glossary.html)
- Snyder, J. P. (1987). *Map projections: a working manual*. US Geological Survey Professional Paper 1395. [Link](https://doi.org/10.3133/pp1395)
