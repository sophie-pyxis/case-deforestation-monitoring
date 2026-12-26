import geopandas as gpd
import pytest
from shapely.geometry import Polygon, box

from deforestation.pipeline import area_by_municipality, prepare, priorities
from deforestation.synthetic import alerts, municipalities

PLACES = gpd.GeoDataFrame(
    {"municipality": ["west", "east"]},
    geometry=[box(-45, -20, -44, -19), box(-44, -20, -43, -19)],
    crs="EPSG:4674",
)


def layer(*shapes, month="2025-08"):
    return gpd.GeoDataFrame(
        {"month": month}, index=range(len(shapes)), geometry=list(shapes)
    ).set_crs("EPSG:4674")


def test_an_alert_on_the_border_is_split_not_doubled():
    alert = layer(box(-44.1, -19.6, -43.9, -19.5))
    result = area_by_municipality(alert, PLACES).set_index("municipality")["area_ha"]
    assert result.sum() == pytest.approx(prepare(alert).area.sum() / 10_000)
    assert result["west"] == pytest.approx(result["east"], rel=0.01)


def test_overlapping_alerts_count_once():
    shape = box(-44.6, -19.6, -44.5, -19.5)
    once = area_by_municipality(layer(shape), PLACES)["area_ha"].sum()
    assert area_by_municipality(layer(shape, shape), PLACES)["area_ha"].sum() == pytest.approx(once)


def test_area_matches_the_ellipsoid_where_one_utm_zone_does_not():
    shape = box(-50.9, -19.6, -50.8, -19.5)
    frame = layer(shape)
    truth = abs(frame.crs.get_geod().geometry_area_perimeter(shape)[0])
    assert prepare(frame).area.sum() == pytest.approx(truth, rel=1e-3)
    assert abs(frame.to_crs("EPSG:31983").area.sum() / truth - 1) > 5e-3


def test_broken_geometry_is_repaired_and_unknown_crs_is_refused():
    bow = Polygon([(-44.6, -19.6), (-44.5, -19.5), (-44.5, -19.6), (-44.6, -19.5)])
    assert area_by_municipality(layer(bow), PLACES)["area_ha"].sum() > 0
    with pytest.raises(ValueError, match="coordinate system"):
        prepare(gpd.GeoDataFrame(geometry=[bow]))


def test_area_outside_every_municipality_is_reported():
    result = area_by_municipality(layer(box(-45.1, -19.6, -44.9, -19.5)), PLACES)
    assert result.attrs["outside_ha"] == pytest.approx(result["area_ha"].sum(), rel=0.01)


def test_ranking_uses_share_of_territory():
    places = municipalities()
    table = priorities(area_by_municipality(alerts(), places), places)
    assert table["share_pct"].is_monotonic_decreasing and len(table) == 10
