"""Download the small public clip again, from the official INPE service, and check that it is the same.

What it does: asks TerraBrasilis for the 2024 clearings in one small box and keeps three attributes.
Who calls it: a person who wants to verify data/prodes_clip.geojson; no test and no task calls it.
What it returns: writes the file; the only program in this repository that uses the internet.

    WFS query (latitude first!) -> CSV -> swap the axes -> 7 decimals -> data/prodes_clip.geojson
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# The service answers with a table in CSV.
import csv

# The table arrives as text and is read like a file.
import io

# The clip is kept as GeoJSON.
import json

# Shapes come as long text, longer than the usual limit of the CSV reader.
import sys

# Special characters in the filter must be encoded.
import urllib.parse

# The standard library is enough for one request.
import urllib.request

# Paths work the same on all systems.
from pathlib import Path

# Shapely reads the text form of the shapes.
import shapely

# The public service of the monitoring programme.
SERVICE = "https://terrabrasilis.dpi.inpe.br/geoserver/ows"
# This server expects latitude first; with longitude first it answers with zero features and no error.
FILTER = "year=2024 AND BBOX(geom,-7.5,-55.2,-7.3,-55.0)"
# The words of the query, as the WFS standard names them.
QUERY = {
    # Web Feature Service, the OGC standard for vector data.
    "service": "WFS",
    # Version 2 uses the axis order of the coordinate system.
    "version": "2.0.0",
    # Ask for shapes, not for pictures.
    "request": "GetFeature",
    # Yearly clear cuts in the Legal Amazon.
    "typeNames": "prodes-legal-amz:yearly_deforestation",
    # GeoJSON from this server has only 4 decimals, about 11 m; CSV has them all.
    "outputFormat": "csv",
    # The box and the year.
    "CQL_FILTER": FILTER,
}
# The file that the study reads.
TARGET = Path(__file__).resolve().parents[1] / "data" / "prodes_clip.geojson"


# Runs only when a person asks for it.
def main() -> None:
    """Download, reduce and write the clip."""
    # The largest shape is longer than the usual limit of 128 KB.
    csv.field_size_limit(10_000_000)
    # The address with the encoded query.
    address = f"{SERVICE}?{urllib.parse.urlencode(QUERY)}"
    # One minute is enough for a small box.
    with urllib.request.urlopen(address, timeout=60) as answer:
        # The table has one line for each polygon.
        rows = list(csv.DictReader(io.StringIO(answer.read().decode("utf-8"))))
    # A stable order makes two downloads easy to compare.
    rows.sort(key=lambda row: row["uuid"])
    # The reduced features are collected here.
    features = []
    # New short ids replace the official ones, which we do not need.
    for number, row in enumerate(rows, start=1):
        # The text holds latitude first, so both columns are swapped here.
        shape = shapely.transform(shapely.from_wkt(row["geom"]), lambda points: points[:, ::-1].round(7))
        # Only the image day and the official area are kept: nothing about land or people.
        facts = {"id": f"prodes-{number:02d}", "seen": row["image_date"], "area_km": float(row["area_km"])}
        # One feature in the form of the standard.
        features.append({"type": "Feature", "properties": facts, "geometry": json.loads(shapely.to_geojson(shape))})
    # The old "crs" entry is kept, because the data is in SIRGAS 2000 and not in WGS 84.
    crs = {"type": "name", "properties": {"name": "EPSG:4674"}}
    # Everything in one collection.
    content = {"type": "FeatureCollection", "crs": crs, "features": features}
    # Compact text keeps the repository small.
    TARGET.write_text(json.dumps(content, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    # Tell the person what happened.
    print(f"{len(features)} polygons written to {TARGET}", file=sys.stderr)


# Never on import, so a test cannot start a download.
if __name__ == "__main__":
    # The one request of this program.
    main()
