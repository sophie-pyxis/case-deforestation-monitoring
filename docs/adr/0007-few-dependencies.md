**English** | [Português](../pt-BR/adr/0007-few-dependencies.md)

# 0007: Three libraries, and no spatial database

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Version 1 needed GeoPandas, pandas, Shapely, pyproj and NumPy. DuckDB Spatial, H3 and GeoParquet are popular for this kind of work. Each was measured with `uv run tools/alternatives.py`.

## Decision

Use Shapely, pyproj and NumPy. Read GeoJSON with the standard library.

## Options refused

- **DuckDB Spatial:** the extension is not in the Python package. It is downloaded at run time, which breaks the promise that tests need no internet. The data here fits in memory.
- **H3 for measuring:** hexagons follow the edge badly. The same ground is -13.60% at resolution 8, +4.24% at 9, +0.22% at 10 and +0.90% at 11. H3 is good for grouping, not for a legal area.
- **GeoParquet:** the alerts take 32 KB instead of 103 KB. pyarrow takes 134 MB. That is a good trade for millions of rows, and a bad one here.
- **GeoPandas:** convenient, but it hid two defects of version 1, because rows with a missing month or shape were dropped in silence.

## Consequences

- Wheels exist for Python 3.12 and 3.15 on Linux, Windows and macOS (pyproj asks for macOS 14 or newer).
- A reader who knows GeoPandas has to learn a few Shapely functions.

## Time to change

The input reaches millions of polygons, or several people ask questions in SQL. Then GeoParquet and a spatial database earn their place.

## Sources

- DuckDB documentation, *Spatial extension*. [Link](https://duckdb.org/docs/2.0/core_extensions/spatial/overview.html)
- H3 documentation, *Tables of cell statistics across resolutions*. [Link](https://h3geo.org/docs/core-library/restable)
- *GeoParquet specification*, version 1.1.0. [Link](https://geoparquet.org/releases/v1.1.0/)
