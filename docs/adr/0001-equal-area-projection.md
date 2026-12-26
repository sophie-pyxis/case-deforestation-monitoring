**English** | [Português](../pt-BR/adr/0001-equal-area-projection.md)

# 0001: Measure in an equal-area projection

**Status:** accepted; the exact projection was changed by [0004](0004-published-projection-code.md) | **Architect:** Sophie Pyxis

## Context

Brazil is wide. A UTM zone is made for six degrees of longitude, and the country has almost forty. Far from its zone, UTM 22 adds up to 17% to an area. Web Mercator adds 42% in the far south.

## Decision

Project to an equal-area projection for Brazil before measuring, and compare the total with the area on the ellipsoid.

## Options refused

- One UTM zone for everything: simple, and wrong at the edges.
- One zone per municipality: exact enough, but every join needs two systems.
- Square degrees times a constant: no projection to explain, and an error that grows with the latitude.

## Consequences

- Areas agree with the ellipsoid. The run stops when they differ by more than 0.01%.
- Shapes look different on a map, so another projection is better for drawing.

## Time to change

The work covers another country, or somebody needs distances and angles as well as areas.

## Sources

- Snyder, J. P. (1987). *Map projections: a working manual*. US Geological Survey Professional Paper 1395. [Link](https://doi.org/10.3133/pp1395)
- Karney, C. F. F. (2013). Algorithms for geodesics. *Journal of Geodesy*, 87(1). [Link](https://doi.org/10.1007/s00190-012-0578-z)
