# 0001: Measure in an equal-area projection

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Minas Gerais crosses UTM zones 22, 23 and 24. In zone 23, areas in the far west are wrong by more than 0.5%.

## Decision

Project to Albers equal-area for Brazil before measuring.

## Options refused

- EPSG:31983 for everything: simple, and wrong at the edges.
- One zone per municipality: exact, but hard to join.

## Consequences

- Areas agree with the ellipsoid within 0.1% in the test.
- Shapes look different on a map, so use another projection to draw.

## Sources

- Snyder, J. P. (1987). *Map projections: a working manual*. US Geological Survey Professional Paper 1395. [Link](https://doi.org/10.3133/pp1395)
- ISO 19111:2019. *Geographic information: referencing by coordinates*. [Link](https://www.iso.org/standard/74039.html)
