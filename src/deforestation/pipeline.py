"""Deforested area per municipality and month, without counting any hectare twice."""

from __future__ import annotations

import geopandas as gpd
import pandas as pd

# Albers equal-area for Brazil. Minas Gerais spans three UTM zones, so one zone distorts area.
EQUAL_AREA = (
    "+proj=aea +lat_1=-2 +lat_2=-22 +lat_0=-12 +lon_0=-54 +x_0=0 +y_0=0 +ellps=GRS80 +units=m"
)
HECTARE = 10_000


class ReconciliationError(RuntimeError):
    """Area was lost or invented between the input and the result."""


def prepare(frame: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    if frame.crs is None:
        raise ValueError("the layer has no coordinate system: ask the source, do not guess")
    fixed = frame.assign(geometry=frame.geometry.make_valid())
    return fixed.to_crs(EQUAL_AREA)


def area_by_municipality(alerts: gpd.GeoDataFrame, places: gpd.GeoDataFrame) -> pd.DataFrame:
    alerts, places = prepare(alerts), prepare(places)
    merged = alerts.dissolve("month").reset_index()[["month", "geometry"]]
    pieces = gpd.overlay(
        merged, places[["municipality", "geometry"]], how="intersection", keep_geom_type=True
    )
    # The area is measured after the cut. Measured before, a border alert counts in full twice.
    pieces["area_ha"] = pieces.area / HECTARE
    outside = merged.overlay(places[["geometry"]], how="difference").area.sum() / HECTARE
    total = merged.area.sum() / HECTARE
    if abs(total - outside - pieces["area_ha"].sum()) > total * 1e-6:
        raise ReconciliationError(f"{total:.2f} ha in, {pieces['area_ha'].sum():.2f} ha out")
    result = pieces.groupby(["month", "municipality"], as_index=False)["area_ha"].sum()
    result.attrs["outside_ha"] = outside
    return result


def priorities(areas: pd.DataFrame, places: gpd.GeoDataFrame, top: int = 10) -> pd.DataFrame:
    """Rank by share of territory, so that small municipalities are not hidden by large ones."""
    projected = prepare(places)
    size = pd.Series((projected.area / HECTARE).values, index=projected["municipality"])
    total = areas.groupby("municipality")["area_ha"].sum()
    table = pd.DataFrame({"area_ha": total, "share_pct": 100 * total / size}).dropna()
    return table.sort_values("share_pct", ascending=False).head(top).round(3)


def main() -> None:
    from .synthetic import alerts, municipalities

    places = municipalities()
    areas = area_by_municipality(alerts(), places)
    print(areas.groupby("month")["area_ha"].sum().round(1).to_string())
    print(f"outside the municipalities: {areas.attrs['outside_ha']:.1f} ha\n")
    print(priorities(areas, places, 5).to_string())


if __name__ == "__main__":
    main()
