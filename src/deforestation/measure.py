"""Turn alerts into hectares per place and month: the rules of the case, with no files and no network.

What it does: repairs shapes, joins overlaps, gives each hectare to one month, cuts at the borders.
Who calls it: __main__.py for files, experiments.py for the synthetic forest, and the tests.
What it returns: a `Report`; it raises a `MeasurementError` when the parts do not add up.

    alerts -> repair -> equal area -> smaller than the minimum? -> join, first month wins
                                              |                          |
                                              +-> counted as dropped     v
    places -> repair -> equal area ------------------------------> cut at the borders
                                                                         |
                                     Report <- parts equal whole? <------+
"""

# Lets annotations name types that are defined later.
from __future__ import annotations

# Counter finds an id that is used twice; defaultdict adds hectares per place.
from collections import Counter, defaultdict

# Sequence accepts lists and tuples alike.
from collections.abc import Sequence

# Frozen records cannot be changed by accident after they were checked.
from dataclasses import dataclass

# An alert has a calendar day, not a moment, because maps are published per day.
from datetime import date

# NumPy adds the pieces without a Python loop.
import numpy as np

# Shapely owns the geometry operations.
import shapely

# The spatial index finds the places near an alert without testing all of them.
from shapely import STRtree
from shapely.geometry.base import BaseGeometry  # The common type of every shape.

# Each cause of a stop has its own name.
from .errors import BadIdError, BadShapeError, ReconciliationError

# Projection rules live in their own file, because they are a subject of their own.
from .projection import DEGREES, EQUAL_AREA, HECTARE, Shapes, ellipsoid_hectares, reproject, to_equal_area

# Type number of a polygon in Shapely; lines and points have no surface.
POLYGON = 3
# The parts may differ from the whole by one part in a million, which is rounding.
TOLERANCE = 1e-6
# Two independent rulers may differ by one part in ten thousand.
RULER_TOLERANCE = 1e-4


# The smallest set of facts that the rules need about an alert.
@dataclass(frozen=True)
class Alert:
    """One polygon that a satellite system reported as new clearing."""

    # Lets an error message point at one alert.
    id: str
    # The day on which the image was taken, not the day of the cut.
    seen: date
    # Coordinates in the system that the caller names.
    shape: BaseGeometry | None


# A municipality, a property or a reserve: the rule is the same for all.
@dataclass(frozen=True)
class Place:
    """One territory that receives a number."""

    # Use an official code: in Brazil several municipalities share one name.
    id: str
    # Coordinates in the same system as the alerts.
    shape: BaseGeometry | None


# One line of the published table.
@dataclass(frozen=True)
class Row:
    """New hectares of one place in one month."""

    # Year and month, for example 2025-08.
    month: str
    # The id of the place.
    place: str
    # Hectares seen there for the first time.
    hectares: float


# The table travels with everything that is needed to judge it.
@dataclass(frozen=True)
class Report:
    """The result and the amounts that explain it."""

    # New hectares by month and place.
    rows: tuple[Row, ...]
    # Each hectare once, whether or not it is inside a place.
    total: float
    # Hectares that are in no place: they are reported, not hidden.
    outside: float
    # Hectares claimed by several places: the rows add up to this much more than the ground.
    shared: float
    # Hectares in alerts under the minimum size.
    dropped: float
    # How many alerts were under the minimum size.
    dropped_alerts: int
    # Ids of alerts whose shape was broken and was repaired.
    repaired: tuple[str, ...]


# Lines and points come out of a repair and must not reach the sum.
def polygons(shapes: Shapes) -> Shapes:
    """Return every polygon inside the shapes, one by one."""
    # The first pass opens collections, the second opens multi-part shapes.
    parts = shapely.get_parts(shapely.get_parts(shapes))
    # Only surfaces have an area.
    return np.asarray(parts[shapely.get_type_id(parts) == POLYGON], dtype=object)


# Runs before any other step, so later steps can trust the shapes.
def _repair(names: Sequence[str], shapes: Sequence[BaseGeometry | None]) -> tuple[Shapes, tuple[str, ...]]:
    """Return shapes that have a surface, and the names of those that were broken."""
    # A repeated id hides either a double load or two places with one name.
    twice = [name for name, count in Counter(names).items() if count > 1]
    # Stop now, while the message can still name the row.
    if twice:
        # One example is enough to start looking.
        raise BadIdError(f"id {twice[0]!r} is used more than once: use an official code, not a name")
    # Filled item by item, because NumPy would try to open the shapes by itself.
    raw = np.empty(len(shapes), dtype=object)
    # An array lets Shapely work on all shapes in one call.
    raw[:] = list(shapes)
    # A crossed outline has no clear inside, so its area would be wrong.
    valid = shapely.is_valid(raw)
    # Good shapes stay untouched; only the broken ones pay for the repair.
    result = raw.copy()
    # A spike leaves a line behind after the repair, so only surfaces are kept.
    for index in np.flatnonzero(~valid & ~shapely.is_missing(raw)):
        # One shape in, one shape out, so names and shapes stay in step.
        result[index] = shapely.multipolygons(polygons(np.array([shapely.make_valid(raw[index])], dtype=object)))
    # A missing shape has no area at all, which here must read as zero.
    empty = np.flatnonzero(~(shapely.area(result) > 0))
    # Skipping it in silence would lose an alert.
    if empty.size:
        # The name lets the owner of the data correct it.
        raise BadShapeError(f"{names[int(empty[0])]!r} has no surface to measure")
    # The report lists the repairs, because a repair is a guess about the outline.
    return result, tuple(name for name, good in zip(names, valid, strict=True) if not good)


# Without this rule, one place seen in two months counts twice in the year.
def first_seen(months: Sequence[str], shapes: Shapes) -> dict[str, BaseGeometry]:
    """Give each piece of ground to the first month in which it was seen."""
    # Starts with no ground at all.
    known: BaseGeometry = shapely.Polygon()
    # Month by month, in the order of the calendar.
    result: dict[str, BaseGeometry] = {}
    # An array of text can be compared with one month in one step.
    labels = np.array(months)
    # Year-month text sorts in calendar order.
    for month in sorted(set(months)):
        # Joining the shapes makes overlaps count once.
        joined = shapely.union_all(shapes[labels == month])
        # Ground from earlier months is not new.
        result[month] = shapely.difference(joined, known)
        # Remember it for the months that follow.
        known = shapely.union(known, joined)
    # The pieces do not overlap each other, so months can be added.
    return result


# The cut comes before the measurement; the other order gives a border alert to both sides.
def _share_out(ground: BaseGeometry, places: Shapes, tree: STRtree, land: BaseGeometry) -> tuple[list[float], ...]:
    """Return square metres per place, then [outside], then [shared]."""
    # Small separate parts are faster to cut than one huge shape.
    parts = polygons(np.array([ground], dtype=object))
    # The index gives only pairs that really touch.
    part, place = tree.query(parts, predicate="intersects")
    # The piece of each part that belongs to each place.
    pieces = shapely.intersection(parts[part], places[place])
    # Add the pieces of each place.
    square_metres = np.bincount(place, weights=shapely.area(pieces), minlength=len(places))
    # Joined pieces show how much ground is really inside some place.
    covered = float(shapely.area(shapely.union_all(pieces)))
    # Parts that are fully inside need no further cut, which saves most of the time.
    edge = parts[~shapely.covers(land, parts)]
    # Measured on its own and not as a remainder, so the final check can find a mistake.
    outside = float(shapely.area(shapely.difference(edge, land)).sum())
    # The whole, the pieces and the rest come from three different operations.
    whole = float(shapely.area(ground))
    # They must agree, or something was lost or invented.
    if abs(whole - covered - outside) > max(1.0, whole * TOLERANCE):
        # Both numbers are shown, so the size of the problem is clear.
        raise ReconciliationError(f"{whole / HECTARE:.2f} ha in, {(covered + outside) / HECTARE:.2f} ha out")
    # Pieces above the covered ground belong to more than one place.
    return square_metres.tolist(), [outside], [float(square_metres.sum()) - covered]


# The one function that a caller needs.
def measure(alerts: Sequence[Alert], places: Sequence[Place], crs: str | None, min_ha: float = 0.0) -> Report:
    """Return new hectares per place and month, with what was left out and why."""
    # Repair first, because a broken shape cannot be projected with safety.
    alert_shapes, repaired = _repair([a.id for a in alerts], [a.shape for a in alerts])
    # The places get the same treatment as the alerts.
    place_shapes, _ = _repair([p.id for p in places], [p.shape for p in places])
    # From here on, one square unit is one square metre on the ground.
    grounds, areas = to_equal_area(alert_shapes, crs), to_equal_area(place_shapes, crs)
    # The minimum is applied to each alert, as monitoring systems do.
    size = shapely.area(grounds) / HECTARE
    # True marks the alerts that stay.
    kept = size >= min_ha
    # The month comes from the day of the image.
    months = [a.seen.strftime("%Y-%m") for a, stays in zip(alerts, kept, strict=True) if stays]
    # After this step, months can be added without counting ground twice.
    fresh = first_seen(months, grounds[kept])
    # Built once and used for every month.
    tree, land = STRtree(areas), shapely.union_all(areas)
    # Preparing the shape makes thousands of questions about it fast.
    shapely.prepare(land)
    # The lines of the table are collected here.
    rows: list[Row] = []
    # These three amounts grow month by month.
    total = outside = shared = 0.0
    # One month at a time keeps the memory small.
    for month, ground in fresh.items():
        # Cut, measure and check this month.
        found, beyond, doubled = _share_out(ground, areas, tree, land)
        # Places with nothing new get no line.
        rows += [Row(month, p.id, m / HECTARE) for p, m in zip(places, found, strict=True) if m > 0]
        # Every amount is changed to hectares in the same way.
        total += float(shapely.area(ground)) / HECTARE
        # Ground in no place still belongs to the total.
        outside += beyond[0] / HECTARE
        # Ground in several places is shown apart.
        shared += doubled[0] / HECTARE
    # Back to degrees, for a ruler that uses no projection.
    in_degrees = reproject(polygons(np.array(list(fresh.values()), dtype=object)), EQUAL_AREA, DEGREES)
    # It finds errors that the first ruler cannot see.
    second = ellipsoid_hectares(in_degrees)
    # Agreement of two rulers is the reason to trust the number.
    if abs(total - second) > max(0.01, total * RULER_TOLERANCE):
        # This happens when somebody changes the projection for one that bends areas.
        raise ReconciliationError(f"{total:.2f} ha on the map, {second:.2f} ha on the ellipsoid")
    # Left out is not the same as lost: the report says how much.
    dropped = float(size[~kept].sum())
    # Everything needed to defend the number travels with it.
    return Report(tuple(rows), total, outside, shared, dropped, int((~kept).sum()), repaired)


# Hectares favour large places; the share shows where the pressure is highest.
def ranking(report: Report, places: Sequence[Place], crs: str | None, top: int = 10) -> list[tuple[str, float, float]]:
    """Return (place, hectares, percent of its territory), the highest share first."""
    # The names are needed three times below.
    names = [place.id for place in places]
    # The same repair as for the measurement, or the shares would not match.
    shapes, _ = _repair(names, [place.shape for place in places])
    # Territory in hectares, measured with the same ruler.
    size = dict(zip(names, (shapely.area(to_equal_area(shapes, crs)) / HECTARE).tolist(), strict=True))
    # Months can be added because each hectare has only one month.
    total: defaultdict[str, float] = defaultdict(float)
    # One pass over the table.
    for row in report.rows:
        # Add this month to the place.
        total[row.place] += row.hectares
    # The share is in percent, because a fraction is easy to misread.
    table = [(place, hectares, 100 * hectares / size[place]) for place, hectares in total.items()]
    # The name breaks ties, so two runs give the same order.
    return sorted(table, key=lambda line: (-line[2], line[0]))[:top]
