"""Read alerts and places from GeoJSON files, so that you can measure your own layers.

What it does: opens a file, finds its coordinate system, and builds the records of the rules.
Who calls it: __main__.py and the tests that use the public PRODES clip.
What it returns: (records, coordinate system).

    file.geojson -> features -> Alert or Place
         |
         +-> old "crs" entry, or WGS 84 as the standard says -> code for measure()
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# GeoJSON is JSON, so no extra library is needed.
import json

# The date of an alert is a calendar day.
from datetime import date

# Paths work the same on all systems.
from pathlib import Path

# A decoded file can hold any kind of value.
from typing import Any

# This turns the coordinates of a feature into a shape.
from shapely.geometry import shape
from shapely.geometry.base import BaseGeometry  # The common type of every shape.

# A bad day is named, with the id of its alert.
from .errors import BadDateError
from .measure import Alert, Place  # The records that the rules understand.

# RFC 7946 fixes WGS 84 for every file without a "crs" entry, so this is a rule and not a guess.
STANDARD_CRS = "EPSG:4326"


# Both kinds of layer start in the same way.
def _features(path: Path) -> tuple[list[dict[str, Any]], str]:
    """Return the features of a file and its coordinate system."""
    # The standard asks for UTF-8.
    content = json.loads(path.read_text(encoding="utf-8"))
    # Files made before 2016 may name another system, and many tools still write it.
    crs = content.get("crs", {}).get("properties", {}).get("name", STANDARD_CRS)
    # The features come in the order of the file.
    return content["features"], crs


# A feature without a shape is allowed by the standard; measure() refuses it by name.
def _shape(feature: dict[str, Any]) -> BaseGeometry | None:
    """Return the shape of a feature, or None."""
    # shape() cannot read an empty entry.
    return shape(feature["geometry"]) if feature.get("geometry") else None


# An alert needs an id and the day of its image.
def read_alerts(path: Path) -> tuple[list[Alert], str]:
    """Read alerts with the properties `id` and `seen` (YYYY-MM-DD)."""
    # Open the file once.
    features, crs = _features(path)
    # The records are collected in order.
    alerts: list[Alert] = []
    # One record for each feature.
    for feature in features:
        # The attributes of this feature.
        facts = feature["properties"]
        # A missing day must stop the run, or the alert would leave the table in silence.
        try:
            # Only a full ISO date is accepted.
            seen = date.fromisoformat(facts.get("seen") or "")
        # Empty text and wrong text end here.
        except ValueError as error:
            # The id lets the owner of the data correct it.
            raise BadDateError(f"alert {facts.get('id')!r} has no valid day: {facts.get('seen')!r}") from error
        # Ids are text, because codes may start with a zero.
        alerts.append(Alert(str(facts["id"]), seen, _shape(feature)))
    # The system goes with the data.
    return alerts, crs


# A place needs only an id.
def read_places(path: Path) -> tuple[list[Place], str]:
    """Read places with the property `id`."""
    # Open the file once.
    features, crs = _features(path)
    # The system goes with the data.
    return [Place(str(feature["properties"]["id"]), _shape(feature)) for feature in features], crs


# Used to compare our measurement with a number that the supplier publishes.
def sum_of(path: Path, name: str) -> float:
    """Add one numeric attribute over all features of a file."""
    # Only the attribute is read; the shapes play no part.
    return float(sum(feature["properties"][name] for feature in _features(path)[0]))
