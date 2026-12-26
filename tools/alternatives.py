"""Measure the technologies that this project refused, so that ADR 0007 has numbers and not opinions.

What it does: measures the same ground with H3 cells, writes GeoParquet, and asks DuckDB for its extension.
Who calls it: a person, with `uv run tools/alternatives.py`; no task and no test needs these packages.
What it returns: prints one line for each alternative.

    synthetic alerts -> H3 cells / GeoParquet bytes / DuckDB spatial -> numbers for docs/adr/0007
"""

# The block below tells uv which packages to install in a temporary environment.
# /// script
# requires-python = ">=3.12"
# dependencies = ["duckdb==2.0.1", "h3==4.5.1", "pyarrow==27.0.0", "shapely==2.2.0", "pyproj==3.8.0"]
# ///

# Reads the size of an installed package.
import importlib.metadata

# Writes the GeoParquet file in memory.
import io

# Makes the package of this repository visible without an install.
import sys

# Paths work the same on all systems.
from pathlib import Path

# The three alternatives.
import duckdb
import h3  # Hexagonal cells of fixed sizes.
import numpy as np  # Arrays of shapes.
import pyarrow as pa  # Tables for Parquet.
import pyarrow.parquet as pq  # The Parquet writer.
import shapely  # The geometry library that the project uses.

# The package lives in src/ and is not installed in this temporary environment.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

# The same alerts and rulers as in the study.
from deforestation.experiments import REFERENCE_MIN, as_alerts
from deforestation.projection import EQUAL_AREA, hectares_on  # The true areas.
from deforestation.satellite import watch_all  # What the satellites saw.
from deforestation.world import make_world  # The synthetic forest.


# Runs all comparisons in a few seconds.
def main() -> None:
    """Print one line for each alternative."""
    # The alerts of the year, repaired as in the pipeline.
    shapes = shapely.make_valid(np.array([a.shape for a in as_alerts(watch_all(make_world()))], dtype=object))
    # Only alerts that the reference counts.
    kept = shapes[hectares_on(shapes, EQUAL_AREA) >= REFERENCE_MIN]
    # The joined ground.
    ground = shapely.union_all(kept)
    # The reference in hectares.
    truth = float(hectares_on(np.array([ground], dtype=object), EQUAL_AREA)[0])
    # Four sizes of hexagon.
    for resolution in (8, 9, 10, 11):
        # A cell counts when its centre is inside.
        cells = {c for part in shapely.get_parts(ground) for c in h3.geo_to_cells(part.__geo_interface__, resolution)}
        # The true area of each cell.
        hectares = sum(h3.cell_area(cell, "m^2") for cell in cells) / 10_000
        # The error comes from the edge of each clearing.
        print(f"h3 resolution {resolution}: {len(cells)} cells, {100 * (hectares / truth - 1):+.2f}%")
    # A file in memory is enough to know its size.
    target = io.BytesIO()
    # GeoParquet keeps shapes as WKB bytes in a column.
    pq.write_table(pa.table({"geometry": shapely.to_wkb(kept)}), target, compression="zstd")
    # The same shapes as text.
    text = sum(len(shapely.to_geojson(shape)) for shape in kept)
    # Smaller, but both are tiny here.
    print(f"parquet {len(target.getvalue()) // 1000} KB, geojson {text // 1000} KB")
    # The price of each package on the disk.
    for name in ("pyarrow", "duckdb", "h3", "shapely", "pyproj"):
        # Every file that belongs to the package.
        files = [Path(str(entry.locate())) for entry in importlib.metadata.files(name) or []]
        # Missing files are normal for compiled caches.
        size = sum(path.stat().st_size for path in files if path.exists())
        # Whole megabytes are precise enough.
        print(f"{name}: {size // 1_000_000} MB")
    # The question is whether the extension comes with the package.
    try:
        # LOAD never downloads anything; INSTALL would.
        duckdb.connect(config={"extension_directory": "does-not-exist"}).execute("LOAD spatial")
    # This is the expected answer.
    except duckdb.Error as error:
        # The first line says enough.
        print(f"duckdb spatial: {str(error).splitlines()[0][:60]}...")


# Runs only as a script.
if __name__ == "__main__":
    # Prints all lines in a few seconds.
    main()
