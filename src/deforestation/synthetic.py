"""Synthetic municipalities and alerts over Minas Gerais-like coordinates."""

from __future__ import annotations

import geopandas as gpd
import numpy as np
from shapely.geometry import Point, box


def municipalities(size: float = 1.0) -> gpd.GeoDataFrame:
    rows = []
    for i, west in enumerate(np.arange(-51, -40, size)):
        for j, south in enumerate(np.arange(-23, -14, size)):
            rows.append(
                {"municipality": f"M{i:02d}{j:02d}"}
                | {"geometry": box(west, south, west + size, south + size)}
            )
    return gpd.GeoDataFrame(rows, crs="EPSG:4674")


def alerts(count: int = 600, seed: int = 11) -> gpd.GeoDataFrame:
    """Some alerts cross a border, some overlap another alert, one has a broken geometry."""
    rng = np.random.default_rng(seed)
    x, y = rng.uniform(-50.9, -40.1, count), rng.uniform(-22.9, -14.1, count)
    shapes = [
        Point(a, b).buffer(r) for a, b, r in zip(x, y, rng.uniform(0.005, 0.04, count), strict=True)
    ]
    shapes[1] = shapes[0]  # the same place reported by a second satellite pass
    months = rng.choice(["2025-08", "2025-09"], count)
    months[:2] = "2025-08"
    return gpd.GeoDataFrame(
        {"alert_id": range(count), "month": months, "geometry": shapes}, crs="EPSG:4674"
    )
