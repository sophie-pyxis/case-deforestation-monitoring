"""Make each measurement mistake on purpose, one at a time, and write down its size in hectares.

What it does: compares wrong choices with the reference choice, and the reports with the truth.
Who calls it: `python -m deforestation study`; the figures, the page and the README read its files.
What it returns: two dictionaries: the results, and the map with every answer of the simulator.

    make_world() -> watch_all() -> reference report
                                       |
                                       +-> change one choice -> difference in hectares -> results.json
                                       +-> all combinations  -> table of the simulator  -> world.json
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# The middle delay is a better summary than the mean, because few alerts are very late.
import statistics

# The clip of public data is read from a file.
from pathlib import Path

# Results are plain values that JSON can hold.
from typing import Any

# NumPy holds the tables.
import numpy as np

# Shapely owns the geometry operations.
import shapely

# The common type of every shape.
from shapely.geometry.base import BaseGeometry

# The public clip goes through the same reader as the files of a user.
from .geojson import read_alerts, sum_of
from .measure import Alert, Place, measure, polygons, ranking  # The rules under study.

# The constants and rulers come from the code under study, never from a copy.
from .projection import DEGREES, EQUAL_AREA, HECTARE, Shapes, ellipsoid_hectares, hectares_on
from .satellite import Sighting, watch_all  # The observations, with all their errors.

# The truth and its map.
from .world import DAYS, HEIGHT, WIDTH, World, as_places, calendar, make_world, to_degrees

# The maps that people really use; an empty code means square degrees times a constant.
PROJECTIONS = {
    # The choice of this project.
    "Equal area (Brazil Albers)": EQUAL_AREA,
    # The zone that begins at our longitude.
    "UTM zone 22": "EPSG:31982",
    # The next zone, often used because the office of the analyst is there.
    "UTM zone 23": "EPSG:31983",
    # The map of web pages.
    "Web Mercator": "EPSG:3857",
    # No projection at all.
    "Square degrees": "",
}
# The minimum sizes offered to the reader, in hectares.
MINIMUMS = (0.0, 1.0, 3.0, 6.25, 7.0, 10.0, 25.0)
# The reference keeps alerts of 3 ha or more.
REFERENCE_MIN = 3.0
# Cut-off days offered to the reader: every two weeks.
CUTOFFS = tuple(range(14, DAYS, 14))
# Three ways to add alerts.
RULES = ("Join, then cut at the border", "Add every alert", "Whole alert to each municipality")


# Rounded results are equal on every computer.
def _r(value: float, digits: int = 1) -> float:
    """Round a number and remove a minus sign from zero."""
    # Adding zero changes -0.0 to 0.0.
    return round(float(value), digits) + 0.0


# Metres on the local map are true areas, so the comparison with the truth happens there.
def _ha(shape: BaseGeometry) -> float:
    """Return hectares of a shape on the local map."""
    # One hectare is ten thousand square metres.
    return float(shape.area) / HECTARE


# The join that every comparison needs.
def _joined(sightings: list[Sighting], day: int, minimum: float) -> BaseGeometry:
    """Join the alerts up to a day that reach the minimum size."""
    # The minimum is applied to each alert before the join, as monitoring systems do.
    return shapely.union_all([s.shape for s in sightings if s.day <= day and _ha(s.shape) >= minimum])


# Alerts leave the synthetic world here and become normal input.
def as_alerts(sightings: list[Sighting]) -> list[Alert]:
    """Return sightings as alerts in degrees, with real dates."""
    # All shapes are moved in one call.
    shapes = to_degrees([s.shape for s in sightings])
    # Ids, days and shapes stay in the same order.
    return [Alert(s.id, calendar(s.day), shape) for s, shape in zip(sightings, shapes, strict=True)]


# Every wrong choice is measured against the same reference.
def _choices(world: World, alerts: list[Alert]) -> dict[str, Any]:
    """Change one choice at a time and return the reported hectares."""
    # Municipalities cover the whole study area.
    places = as_places(world.municipalities)
    # The good answer.
    good = measure(alerts, places, DEGREES, REFERENCE_MIN)
    # Repaired like in the pipeline, because very thin strips can cross themselves in degrees.
    shapes = np.asarray(shapely.make_valid(np.array([a.shape for a in alerts], dtype=object)), dtype=object)
    # The size on the ground decides, not the size on a wrong map.
    kept = shapes[hectares_on(shapes, EQUAL_AREA) >= REFERENCE_MIN]
    # The joined ground, in degrees.
    ground = polygons(np.array([shapely.union_all(kept)], dtype=object))
    # The same ground on each map.
    maps = {name: float(hectares_on(ground, code).sum()) for name, code in PROJECTIONS.items()}
    # Each separate area is given in full to every municipality that it touches.
    touched = sum((shapely.intersects(place.shape, ground) * hectares_on(ground, EQUAL_AREA)).sum() for place in places)
    # Properties overlap in one place, as registries do.
    owners = measure(alerts, as_places(world.properties), DEGREES, REFERENCE_MIN)
    # The same rule applied to the reserves.
    reserve = measure(alerts, as_places(world.reserves), DEGREES, REFERENCE_MIN)
    # Without a minimum, all thin strips are kept.
    everything = measure(alerts, places, DEGREES)
    # Named results; the figures use these names.
    return {
        # The number that this project would publish.
        "reference_ha": _r(good.total),
        # How many alerts are behind it.
        "reference_alerts": len(kept),
        # Ground outside all municipalities, caused by the position error of the satellites.
        "outside_ha": _r(good.outside),
        # The map error for each projection, in percent of the reference.
        "projection_percent": {name: _r(100 * (value / good.total - 1), 2) for name, value in maps.items()},
        # The same in hectares.
        "projection_ha": {name: _r(value - good.total) for name, value in maps.items()},
        # Alerts added one by one, so that overlaps count several times.
        "added_ha": _r(hectares_on(kept, EQUAL_AREA).sum()),
        # Border areas counted in full on both sides.
        "whole_ha": _r(touched),
        # Ground claimed by two properties.
        "shared_ha": _r(owners.shared),
        # Reported ground inside a reserve: a question for a field team, not an accusation.
        "in_reserve_ha": _r(reserve.total - reserve.outside),
        # All alerts, strips included.
        "no_minimum_ha": _r(everything.total),
        # How many alerts that means.
        "no_minimum_alerts": len(alerts),
        # Alerts that are smaller than one hectare.
        "under_one_ha_alerts": int((hectares_on(shapes, EQUAL_AREA) < 1).sum()),
        # The ranking that the reference gives.
        "ranking": [[name, _r(ha), _r(share, 2)] for name, ha, share in ranking(good, places, DEGREES)],
    }


# The minimum size trades one error for another.
def _minimum_curve(world: World, sightings: list[Sighting]) -> list[dict[str, float]]:
    """Return missed and false hectares for each minimum size, at the end of the year."""
    # The whole truth of the year.
    truth = world.truth(DAYS)
    # One line for each minimum.
    curve: list[dict[str, float]] = []
    # More steps than the simulator, for a smooth line.
    for minimum in (0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 6.25, 7.0, 8.0, 10.0, 15.0, 20.0, 25.0):
        # What the reader of the report would see.
        seen = _joined(sightings, DAYS, minimum)
        # Real ground that is not in the report.
        missed = _ha(shapely.difference(truth, seen))
        # Reported ground that was never cleared.
        false = _ha(shapely.difference(seen, truth))
        # The total hides both errors, because they have opposite signs.
        curve.append({"minimum": minimum, "reported": _r(_ha(seen)), "missed": _r(missed), "false": _r(false)})
    # Ready for a chart.
    return curve


# One forest could be a lucky case, so the central finding is repeated in ten others.
def _other_forests(count: int = 10) -> dict[str, Any]:
    """Look for the misleading minimum size in several synthetic forests."""
    # Size, distance of the total from the truth, and wrong ground, for each forest.
    sizes, gaps, wrongs = [], [], []
    # Every seed gives other cuts, other clouds and other position errors.
    for seed in range(1, count + 1):
        # A new forest and a new year of observation.
        world = make_world(seed)
        # The satellites get their own numbers.
        sightings, truth = watch_all(world, seed), world.truth(DAYS)
        # One line for each whole number of hectares.
        lines = []
        # The range in which monitoring systems choose their minimum.
        for size in range(1, 11):
            # The report that this minimum would give.
            seen = _joined(sightings, DAYS, size)
            # Both kinds of wrong ground together.
            wrong = _ha(shapely.symmetric_difference(truth, seen))
            # The distance comes first, so min() finds the best total.
            lines.append((abs(_ha(seen) - _ha(truth)) / _ha(truth), size, wrong / _ha(truth)))
        # The most convincing report of this forest.
        gap, size, wrong = min(lines)
        # Percent is easier to compare between forests of different sizes.
        gaps.append(_r(100 * gap, 2))
        # The size that misleads in this forest.
        sizes.append(size)
        # Wrong ground that the convincing total hides.
        wrongs.append(_r(100 * wrong))
    # Ranges show how far one forest may be trusted.
    return {
        # How many forests were tried.
        "count": count,
        # Smallest and largest misleading minimum, in hectares.
        "size_range": [min(sizes), max(sizes)],
        # The worst of the convincing totals, in percent from the truth.
        "largest_gap_percent": max(gaps),
        # Wrong ground behind these totals, in percent of the truth.
        "wrong_range_percent": [min(wrongs), max(wrongs)],
    }


# Lateness has two causes: the calendar of the satellite and the clouds.
def _delays(world: World, sightings: list[Sighting], clear: list[Sighting]) -> dict[str, Any]:
    """Return how late the alerts are, and how many hectares the clouds hide."""
    # Days from the cut to the alert that completes half of it.
    waits: dict[str, list[int]] = {"dry": [], "wet": []}
    # Cuts that no alert covers by the end of the year.
    never = 0
    # Only alerts that the reference would publish.
    kept = [s for s in sightings if _ha(s.shape) >= REFERENCE_MIN]
    # Each real cut is followed on its own.
    for cut in world.clearings:
        # November to April is the wet half of this world.
        season = "wet" if calendar(cut.day).month in (11, 12, 1, 2, 3, 4) else "dry"
        # Nothing of this cut has been seen yet.
        seen: BaseGeometry = shapely.Polygon()
        # Alerts come in the order of time.
        for alert in (s for s in kept if s.day >= cut.day and s.shape.intersects(cut.shape)):
            # Add the part of the cut that this alert shows.
            seen = shapely.union(seen, shapely.intersection(alert.shape, cut.shape))
            # Half of the area is enough to send somebody to look.
            if seen.area >= cut.shape.area / 2:
                # The wait of this cut.
                waits[season].append(alert.day - cut.day)
                # The next alerts do not matter for this cut.
                break
        # The loop ended without a break: the cut was never half seen.
        else:
            # Small cuts under the minimum are most of these.
            never += 1
    # One line for each cut-off day.
    curve: list[dict[str, float]] = []
    # The reader of the report always stands on one of these days.
    for day in CUTOFFS:
        # Truth, normal sky and clear sky on the same day.
        truth, cloudy, bright = world.truth(day), _joined(kept, day, 0), _joined(clear, day, REFERENCE_MIN)
        # Real ground that the report does not have yet.
        missing = _ha(shapely.difference(truth, cloudy))
        # The same with no clouds; the difference between both is the price of the clouds.
        without = _ha(shapely.difference(truth, bright))
        # The four numbers of this day.
        curve.append({"day": day, "truth": _r(_ha(truth)), "missing": _r(missing), "missing_clear": _r(without)})
    # The day with the largest price.
    worst = max(curve, key=lambda line: line["missing"] - line["missing_clear"])
    # Real ground that was seen at all.
    found = shapely.intersection(_joined(kept, DAYS, 0), world.truth(DAYS))
    # Ground that was cut and first reported in the same month of the calendar.
    same_month = 0.0
    # Ground already reported in an earlier month.
    known: BaseGeometry = shapely.Polygon()
    # Months of the monitoring year, in order.
    for month in sorted({calendar(day).strftime("%Y-%m") for day in range(DAYS)}):
        # Alerts of this month, joined.
        joined = shapely.union_all([s.shape for s in kept if calendar(s.day).strftime("%Y-%m") == month])
        # Cuts of this month, joined.
        cut_now = shapely.union_all([c.shape for c in world.clearings if calendar(c.day).strftime("%Y-%m") == month])
        # New ground of the report that is also new ground of the truth.
        same_month += _ha(shapely.intersection(shapely.difference(joined, known), cut_now))
        # Remember it for the next months.
        known = shapely.union(known, joined)
    # Named results; the figures use these names.
    return {
        # The middle wait of cuts made in the dry months.
        "median_days_dry": statistics.median(waits["dry"]),
        # The same for the wet months.
        "median_days_wet": statistics.median(waits["wet"]),
        # The longest wait.
        "longest_days": max(waits["dry"] + waits["wet"]),
        # Cuts that never became an alert of the minimum size.
        "never_seen": never,
        # Percent of the seen ground that lands in a later month than its cut.
        "later_month_percent": _r(100 * (1 - same_month / _ha(found))),
        # The day on which clouds hide most.
        "worst_day": worst["day"],
        # Its date, for the text of the figures.
        "worst_date": calendar(int(worst["day"])).isoformat(),
        # Hectares missing on that day because of clouds.
        "cloud_gap_ha": _r(worst["missing"] - worst["missing_clear"]),
        # Hectares missing on that day for any reason.
        "worst_missing_ha": worst["missing"],
        # Every cut-off day.
        "curve": curve,
    }


# The size of the map error depends on where the shape is.
def _map_errors() -> dict[str, list[list[float]]]:
    """Return the area error in percent of small squares across Brazil."""

    # One test square of a tenth of a degree.
    def error(west: float, south: float, code: str) -> float:
        """Compare one square on a map with the ellipsoid."""
        # Extra points keep the sides on their parallels.
        square: Shapes = np.array([shapely.segmentize(shapely.box(west, south, west + 0.1, south + 0.1), 0.01)])
        # Percent above or below the ellipsoid.
        return _r(100 * (float(hectares_on(square, code)[0]) / ellipsoid_hectares(square) - 1), 2)

    # Two lines across the country at 12 degrees south, and two lines from north to south.
    return {
        # UTM is made for six degrees; the rest of the country is outside.
        "utm_22_by_longitude": [[x, error(x, -12, "EPSG:31982")] for x in range(-74, -34, 2)],
        # Brazil Albers has the same line at zero.
        "albers_by_longitude": [[x, error(x, -12, EQUAL_AREA)] for x in range(-74, -34, 2)],
        # Web Mercator grows with the distance from the equator.
        "mercator_by_latitude": [[y, error(-54, y, "EPSG:3857")] for y in range(-33, 6, 2)],
        # Square degrees have the same kind of error.
        "degrees_by_latitude": [[y, error(-54, y, "")] for y in range(-33, 6, 2)],
    }


# Real polygons with an official area: a check that does not depend on our own world.
def check_prodes(clip: Path) -> dict[str, Any]:
    """Measure the public clip and compare it with the area that INPE publishes."""
    # The clip is read like any file of a user.
    alerts, crs = read_alerts(clip)
    # The same shapes with their official area.
    shapes = np.array([alert.shape for alert in alerts], dtype=object)
    # One place around everything, because only the total matters here.
    around = Place("clip", shapely.box(*shapely.total_bounds(shapes)))
    # The official areas are an attribute in square kilometres, so they never touch our geometry code.
    official = 100 * sum_of(clip, "area_km")
    # Latitude read as longitude: the area looks normal, and only the location check can stop it.
    swapped: Shapes = np.asarray(shapely.transform(shapes, lambda rows: rows[:, ::-1]), dtype=object)
    # Named results; the figures use these names.
    return {
        # How many official polygons.
        "polygons": len(alerts),
        # The sum of the official areas.
        "official_ha": _r(official, 2),
        # Our measurement of the same polygons.
        "measured_ha": _r(measure(alerts, [around], crs).total, 2),
        # What a program without a location check would report after swapping the axes.
        "swapped_ha": _r(ellipsoid_hectares(swapped), 2),
    }


# The page only shows numbers from this table, so it cannot disagree with the Python rules.
def _simulator_table(world: World, sightings: list[Sighting], alerts: list[Alert]) -> dict[str, Any]:
    """Measure every combination that the reader can choose."""
    # Three municipalities, in degrees like the alerts.
    places = np.array([place.shape for place in as_places(world.municipalities)], dtype=object)
    # All alerts, in the same order as the sightings; very thin strips can cross themselves in degrees.
    shapes = np.asarray(shapely.make_valid(np.array([alert.shape for alert in alerts], dtype=object)), dtype=object)
    # Days and sizes choose the alerts of each combination.
    days, sizes = np.array([s.day for s in sightings]), np.array([_ha(s.shape) for s in sightings])
    # The piece of each alert in each municipality.
    pieces = [np.asarray(shapely.intersection(shapes, place), dtype=object) for place in places]
    # Their areas on each map, computed once, because this is the slow part.
    single = {code: np.column_stack([hectares_on(p, code) for p in pieces]) for code in PROJECTIONS.values()}
    # Hectares by projection, rule, minimum, day and municipality.
    table = np.zeros((len(PROJECTIONS), len(RULES), len(MINIMUMS), len(CUTOFFS), len(places)))
    # Missed and false hectares by minimum and day; they do not depend on the other choices.
    errors = np.zeros((len(MINIMUMS), len(CUTOFFS), 2))
    # Each minimum size of the list.
    for m, minimum in enumerate(MINIMUMS):
        # Each cut-off day of the list.
        for d, day in enumerate(CUTOFFS):
            # The alerts that this reader would have.
            kept = (days <= day) & (sizes >= minimum)
            # The ground they cover, each hectare once.
            ground = shapely.union_all(shapes[kept])
            # Cut at the borders.
            cut = np.asarray(shapely.intersection(places, ground), dtype=object)
            # Separate areas, for the rule that does not cut.
            parts = polygons(np.array([ground], dtype=object))
            # True where an area touches a municipality.
            touch = shapely.intersects(parts[:, None], places[None, :])
            # Each map sees the same ground with other sizes.
            for p, code in enumerate(PROJECTIONS.values()):
                # Rule 1: join, then cut.
                table[p, 0, m, d] = hectares_on(cut, code)
                # Rule 2: add the pieces of every alert.
                table[p, 1, m, d] = single[code][kept].sum(axis=0)
                # Rule 3: the whole area to each municipality it touches.
                table[p, 2, m, d] = (touch * hectares_on(parts, code)[:, None]).sum(axis=0)
            # The truth and the report, both in true metres.
            truth, seen = world.truth(day), _joined(sightings, day, minimum)
            # What is missing and what is too much.
            errors[m, d] = _ha(shapely.difference(truth, seen)), _ha(shapely.difference(seen, truth))
    # Whole hectares keep the page small and are precise enough for a reader.
    return {"table": np.rint(table).astype(int).tolist(), "errors": np.rint(errors).astype(int).tolist()}


# The page draws in units of ten metres, with north at the top.
def _path(shape: BaseGeometry, tolerance: float = 12.0) -> str:
    """Return the outline of a shape as an SVG path."""
    # Fewer points make a smaller page; 12 m is less than one pixel on the screen.
    thin = polygons(np.array([shapely.simplify(shape, tolerance)], dtype=object))
    # Holes are drawn as extra rings of the same path.
    rings = [ring for polygon in thin for ring in (polygon.exterior, *polygon.interiors)]
    # Screens count downwards, so the vertical axis is turned.
    turned = [[(x / 10, (HEIGHT - y) / 10) for x, y in ring.coords[:-1]] for ring in rings]
    # M starts a ring, L draws its sides, and Z closes it.
    return "".join("M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in ring) + "Z" for ring in turned)


# Everything that the browser needs to draw the map.
def _map(world: World, sightings: list[Sighting]) -> dict[str, Any]:
    """Return the shapes of the map as SVG paths."""
    # Named layers; simulator.js uses these names.
    return {
        # The size of the drawing in units of ten metres.
        "size": [int(WIDTH / 10), int(HEIGHT / 10)],
        # Water is never cleared ground.
        "river": _path(world.river),
        # Roads are lines, so a thin surface stands for each of them.
        "roads": "".join(_path(shapely.buffer(road, 25)) for road in world.roads),
        # Borders of the municipalities.
        "municipalities": [_path(shape) for shape in world.municipalities.values()],
        # Borders of the properties.
        "properties": [_path(shape) for shape in world.properties.values()],
        # The part of each property that must stay as forest.
        "reserves": [_path(shape) for shape in world.reserves.values()],
        # Real cuts with their day.
        "truth": [[cut.day, _path(cut.shape)] for cut in world.clearings],
        # Alerts with their day, size and outline.
        "alerts": [[s.day, _r(_ha(s.shape), 2), _path(s.shape)] for s in sightings],
    }


# The one function that the command line calls.
def study(clip: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return the results of the study and the data of the page."""
    # Everything is compared with this forest.
    world = make_world()
    # The normal year, and the same year without clouds.
    sightings, clear = watch_all(world), watch_all(world, clear_sky=True)
    # What the pipeline receives.
    alerts = as_alerts(sightings)
    # Every number of the README and the figures comes from here.
    results = {
        # What was really cleared.
        "truth_ha": _r(_ha(world.truth(DAYS))),
        # In how many cuts.
        "clearings": len(world.clearings),
        # Sand that satellites take for a clearing.
        "sandbank_ha": _r(sum(_ha(s) for s in world.sandbanks)),
        # One wrong choice at a time.
        "choices": _choices(world, alerts),
        # The two errors of the minimum size.
        "minimum": _minimum_curve(world, sightings),
        # The same question in other forests.
        "other_forests": _other_forests(),
        # Lateness and clouds.
        "delay": _delays(world, sightings, clear),
        # Map errors across the country.
        "maps": _map_errors(),
        # The check with real polygons.
        "prodes": check_prodes(clip),
    }
    # The lists of choices go with the table, so the page needs no copy of them.
    options = {"projections": list(PROJECTIONS), "rules": list(RULES), "minimums": list(MINIMUMS)}
    # The truth on each cut-off day, in whole hectares.
    truth = [round(_ha(world.truth(day))) for day in CUTOFFS]
    # Dates are text, because JSON has no dates.
    dates = [[day, calendar(day).isoformat()] for day in CUTOFFS]
    # Everything that the page needs.
    page = options | {"days": dates, "truth_ha": truth, **_simulator_table(world, sightings, alerts)}
    # The shapes go under one name.
    return results, page | {"map": _map(world, sightings)}
