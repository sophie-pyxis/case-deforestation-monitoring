"""Prove the rules with small shapes that can be checked by hand.

What it does: holds one test for each way in which the first version lost or invented hectares.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    small shape with a known answer -> measure() -> the same answer, or a named refusal
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# Fixed random numbers make the same alerts in each run.
import random

# The clock guards against slow joins.
import time

# Two months are needed for the rules about time.
from datetime import date

# NumPy joins columns of coordinates.
import numpy as np

# pytest compares decimal numbers and expects errors.
import pytest

# Shapely builds the test shapes.
import shapely

# pyproj makes test data in an old system.
from pyproj import Transformer

# The shapes that go wrong in practice.
from shapely import GeometryCollection, LineString, MultiPolygon, Point, Polygon, box
from shapely.geometry.base import BaseGeometry  # The common type of every shape.

# The public functions, as a reader would import them.
from deforestation import Alert, Place, measure, ranking
from deforestation.errors import BadIdError, BadShapeError, OutsideAreaError  # Named refusals of the rules.
from deforestation.projection import ellipsoid_hectares, reproject, to_equal_area  # The rulers under test.

# SIRGAS 2000 in degrees.
CRS = "EPSG:4674"
# Two neighbours that share the border at 44 degrees west.
PLACES = [Place("west", box(-45, -20, -44, -19)), Place("east", box(-44, -20, -43, -19))]
# A square inside the west side.
SQUARE = box(-44.6, -19.6, -44.5, -19.5)
# Two days in different months.
AUGUST, SEPTEMBER = date(2025, 8, 31), date(2025, 9, 1)


# Most tests need only shapes from one day.
def alerts(*shapes: BaseGeometry | None, seen: date = AUGUST) -> list[Alert]:
    """Return one alert for each shape."""
    # The number is a good enough id for a test.
    return [Alert(str(number), seen, shape) for number, shape in enumerate(shapes)]


# The expected answers come from the ellipsoid and not from the code under test.
def truth(shape: BaseGeometry) -> float:
    """Return hectares on the ellipsoid, with sides that follow the parallels."""
    # Short steps keep the sides on their parallels.
    return ellipsoid_hectares([shapely.segmentize(shape, 0.001)])  # type: ignore[arg-type]  # A list works as an array here.


# The mistake that gives a border alert to both sides.
def test_an_alert_on_the_border_is_split_not_doubled() -> None:
    """Each side gets its half, and the halves add up."""
    # Half of this shape lies on each side.
    shape = box(-44.1, -19.6, -43.9, -19.5)
    # One row for each side.
    rows = {row.place: row.hectares for row in measure(alerts(shape), PLACES, CRS).rows}
    # The sum is the alert, once.
    assert sum(rows.values()) == pytest.approx(truth(shape), rel=1e-4)
    # Both halves have the same size.
    assert rows["west"] == pytest.approx(rows["east"], rel=1e-4)


# Two satellites often send the same clearing.
def test_overlapping_alerts_count_once() -> None:
    """The same shape twice gives the area of one."""
    # Two alerts with the same outline.
    assert measure(alerts(SQUARE, SQUARE), PLACES, CRS).total == pytest.approx(truth(SQUARE), rel=1e-4)


# The first version ranked a place with 200% of its own territory.
def test_ground_seen_in_two_months_belongs_to_the_first() -> None:
    """A place cannot lose more forest than it has."""
    # The whole west side, reported on the last day of August and on the next day.
    twice = [Alert("a", AUGUST, PLACES[0].shape), Alert("b", SEPTEMBER, PLACES[0].shape)]
    # Both months go through the rules together.
    report = measure(twice, PLACES, CRS)
    # The next day is a new month, but not new ground.
    assert [row.month for row in report.rows if row.hectares > 0.01] == ["2025-08"]
    # 100% is the limit of any share.
    assert ranking(report, PLACES, CRS)[0][2] == pytest.approx(100)


# Neighbours are often drawn with different points on the same line.
def test_neighbours_with_different_points_on_their_border_leave_no_gap() -> None:
    """A long border bends in the same way on both sides."""
    # The north side has only its corners.
    north = Place("north", box(-50, -16, -40, -15))
    # The south side has one more point in the middle of the shared border.
    south = Place("south", Polygon([(-50, -17), (-40, -17), (-40, -16), (-45, -16), (-50, -16)]))
    # A clearing across that border.
    shape = box(-45.1, -16.05, -44.9, -15.95)
    # The first version stopped here with 23,688 ha in and 33,563 ha out.
    report = measure(alerts(shape), [north, south], CRS)
    # Nothing falls between the two, and nothing is counted twice.
    assert report.outside < 0.01 and report.shared < 0.01
    # The total is the clearing.
    assert report.total == pytest.approx(truth(shape), rel=1e-4)


# A straight cut across a curved border gave most of this clearing to the wrong neighbour.
def test_a_long_border_stays_on_its_parallel() -> None:
    """A clearing south of the border is not given to the north."""
    # Two wide places with a border at 16 degrees south.
    wide = [Place("north", box(-50, -16, -40, -15)), Place("south", box(-50, -17, -40, -16))]
    # Just south of that border.
    shape = box(-45.1, -16.05, -44.9, -16.0001)
    # Only one place may receive hectares; 84% went north in the first version.
    assert {row.place for row in measure(alerts(shape), wide, CRS).rows if row.hectares > 0.01} == {"south"}


# Old maps of Brazil use SAD69, which lies tens of metres away.
def test_an_old_datum_is_moved_and_not_ignored() -> None:
    """The same ground in SAD69 stays in the same place."""

    # From the new system to the old one.
    move = Transformer.from_crs(4674, 4618, always_xy=True)
    # The clearing touches the border from the west.
    touching = box(-44.01, -19.6, -44, -19.5)
    # The same ground with coordinates of the old system.
    old, west, east = (
        # Every point is moved on its own.
        shapely.transform(shape, lambda rows: np.column_stack(move.transform(rows[:, 0], rows[:, 1])))
        # The alert and both places come from the same old map.
        for shape in (touching, PLACES[0].shape, PLACES[1].shape)
    )
    # The old map gives the same result as the new one.
    report = measure(alerts(old), [Place("west", west), Place("east", east)], "EPSG:4618")

    # Back to degrees of the new system.
    placed = reproject(to_equal_area(np.array([old]), "EPSG:4618"), "EPSG:10857", CRS)[0]
    # Without the shift this would be about 0.0005 degrees away.
    assert placed.bounds == pytest.approx(touching.bounds, abs=1e-6)
    # Nothing leaks to the east.
    assert sum(row.hectares for row in report.rows if row.place == "east") < 0.5


# Latitude first is the most common mistake with files and services.
def test_swapped_axes_are_refused() -> None:
    """Coordinates with latitude first stop the run."""
    # The same square with both axes exchanged.
    swapped = box(-19.6, -44.6, -19.5, -44.5)
    # The first version answered with an empty table and no error.
    with pytest.raises(OutsideAreaError, match="swapped axes"):
        # The location check runs before any measurement.
        measure(alerts(swapped), PLACES, CRS)


# A shape from 179.9 to -179.9 looks like a belt around the whole Earth.
def test_a_shape_across_the_180_degree_meridian_is_refused() -> None:
    """A shape that seems to cover the world stops the run."""
    # Twenty kilometres in Fiji, which a flat reading makes 360 degrees wide.
    belt = Polygon([(179.9, -17), (-179.9, -17), (-179.9, -16.9), (179.9, -16.9)])
    # The first version reported 23,575 ha outside and no error.
    with pytest.raises(OutsideAreaError, match="outside Brazil"):
        # The location check covers this case too.
        measure(alerts(belt), PLACES, CRS)


# Drawing tools often leave a line that sticks out of a shape.
def test_a_spike_is_removed_and_the_surface_is_kept() -> None:
    """A line attached to a square adds no area and does not stop the run."""
    # The outline goes up from a corner and comes back.
    spike = Polygon([(-44.6, -19.6), (-44.5, -19.6), (-44.5, -19.5), (-44.5, -19.4), (-44.5, -19.5), (-44.6, -19.5)])
    # The first version stopped with a TypeError from inside a library.
    report = measure(alerts(spike), PLACES, CRS)
    # The square is all that is left.
    assert report.total == pytest.approx(truth(SQUARE), rel=1e-4)
    # The reader is told that this alert was changed.
    assert report.repaired == ("0",)


# A bow has two halves; both are real surface.
def test_a_crossed_outline_keeps_both_halves() -> None:
    """The repair of a crossed outline does not lose a side."""
    # The second and third corner are exchanged.
    bow = Polygon([(-44.6, -19.6), (-44.5, -19.5), (-44.5, -19.6), (-44.6, -19.5)])
    # Two triangles make half of the square.
    assert measure(alerts(bow), PLACES, CRS).total == pytest.approx(truth(SQUARE) / 2, rel=1e-3)


# Forest left in the middle of a clearing is still forest.
def test_a_hole_is_not_counted() -> None:
    """An island of forest does not count as cleared."""
    # A square with a smaller square taken out.
    ring = box(-44.6, -19.6, -44.5, -19.5) - box(-44.57, -19.57, -44.53, -19.53)
    # The island is missing from the total.
    assert measure(alerts(ring), PLACES, CRS).total == pytest.approx(truth(ring), rel=1e-4)


# Some systems send one alert in several parts, and the parts may overlap.
def test_overlapping_parts_of_one_alert_count_once() -> None:
    """Parts of the same alert are joined."""
    # The two parts share half of their width.
    parts = MultiPolygon([SQUARE, box(-44.55, -19.6, -44.45, -19.5)])
    # The joined shape is one and a half squares wide.
    expected = truth(box(-44.6, -19.6, -44.45, -19.5))
    # The shared half is counted once.
    assert measure(alerts(parts), PLACES, CRS).total == pytest.approx(expected, rel=1e-3)


# Shapes without a surface that really arrive in files.
EMPTY = [None, Polygon(), LineString([(-44.6, -19.6), (-44, -19)]), Point(-44, -19), GeometryCollection()]


# Nothing may leave the sum without a message.
@pytest.mark.parametrize("shape", EMPTY)
def test_an_alert_without_a_surface_is_refused_by_name(shape: BaseGeometry | None) -> None:
    """The message names the alert that has no area."""
    # The first version ignored a missing shape in silence.
    with pytest.raises(BadShapeError, match="'1'"):
        # The good alert comes first, so the name in the message must be the second.
        measure(alerts(SQUARE, shape), PLACES, CRS)


# Two claims on the same ground are normal in land registries.
def test_ground_in_two_places_is_reported_as_shared() -> None:
    """The rows may add up to more than the ground, and the report says by how much."""
    # Both places claim the strip between 44.1 and 44.0 degrees west.
    both = [Place("a", box(-45, -20, -44, -19)), Place("b", box(-44.1, -20, -43, -19))]
    # A clearing inside the strip.
    shape = box(-44.09, -19.6, -44.01, -19.5)
    # The first version stopped here without a way forward.
    report = measure(alerts(shape), both, CRS)
    # The ground exists once.
    assert report.total == pytest.approx(truth(shape), rel=1e-4)
    # The whole clearing is claimed twice.
    assert report.shared == pytest.approx(report.total, rel=1e-6)


# Several municipalities in Brazil have the same name.
def test_two_places_with_one_name_are_refused() -> None:
    """A repeated name stops the run with advice."""
    # Different ground, same name.
    same = [Place("Santa Maria", PLACES[0].shape), Place("Santa Maria", PLACES[1].shape)]
    # The first version added them, and then failed in the ranking.
    with pytest.raises(BadIdError, match="official code"):
        # The names are checked before the shapes.
        measure(alerts(SQUARE), same, CRS)


# Ground in no place must stay visible.
def test_ground_outside_every_place_is_reported() -> None:
    """Half of this clearing has no municipality."""
    # The clearing crosses the outer border.
    report = measure(alerts(box(-45.1, -19.6, -44.9, -19.5)), PLACES, CRS)
    # Half is outside.
    assert report.outside == pytest.approx(report.total / 2, rel=1e-3)


# A minimum is a choice, so its price is shown.
def test_the_minimum_size_says_what_it_dropped() -> None:
    """Small alerts leave the total, but not the report."""
    # A square of about 10 ha beside the large one.
    small = box(-44.3, -19.3, -44.297, -19.297)
    # Only the large one passes.
    report = measure(alerts(SQUARE, small), PLACES, CRS, min_ha=25)
    # The count of what was left out.
    assert report.dropped_alerts == 1
    # And its area.
    assert report.dropped == pytest.approx(truth(small), rel=1e-3)
    # The total has only the large one.
    assert report.total == pytest.approx(truth(SQUARE), rel=1e-4)


# A quiet month is a normal month.
def test_no_alerts_give_an_empty_report() -> None:
    """No alerts mean zero hectares, not an error."""
    # An empty list for the alerts.
    report = measure([], PLACES, CRS)
    # Nothing in the table and nothing in the total.
    assert (report.rows, report.total) == ((), 0.0)


# Small places must not hide behind large ones.
def test_the_ranking_uses_the_share_of_territory() -> None:
    """The same clearing weighs more in a small place."""
    # A small place cut out of the east side.
    places = [PLACES[0], Place("small", box(-43.5, -19.7, -43.3, -19.4))]
    # The larger clearing is in the large place.
    found = alerts(box(-44.6, -19.6, -44.4, -19.5), box(-43.45, -19.6, -43.35, -19.5))
    # Rank the result of the measurement.
    table = ranking(measure(found, places, CRS), places, CRS)
    # Fewer hectares, but a larger share.
    assert [name for name, _, _ in table] == ["small", "west"]


# The first version took 100 times longer for 10 times more alerts.
def test_ten_times_more_alerts_do_not_need_a_hundred_times_the_work() -> None:
    """Six thousand alerts finish well inside the time of a test run."""

    # The generator of this test.
    rng = random.Random(1)
    # Centres spread over ten by nine degrees.
    centres = [Point(rng.uniform(-50.9, -40.1), rng.uniform(-22.9, -14.1)) for _ in range(6_000)]
    # Circles of about 0.5 to 4 km.
    many = alerts(*[centre.buffer(rng.uniform(0.005, 0.04)) for centre in centres])
    # Ninety-nine places of one square degree.
    grid = [Place(f"{x}{y}", box(x, y, x + 1, y + 1)) for x in range(-51, -40) for y in range(-23, -14)]
    # Start the clock.
    start = time.perf_counter()
    # The first version needed about 30 seconds on the computer of the author.
    measure(many, grid, CRS)
    # A wide limit, because CI computers are slow and shared.
    assert time.perf_counter() - start < 15
