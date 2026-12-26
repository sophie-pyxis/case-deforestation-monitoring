"""Grow a synthetic forest whose true cleared area is known, because we cleared it ourselves.

What it does: draws a river, roads, municipalities, properties with a reserve, and ragged clearings.
Who calls it: satellite.py observes this forest; experiments.py compares reports with its truth.
What it returns: one `World`, in metres; the same seed always gives the same world.

    seed -> river + roads -> borders -> properties + reserves
                 |
                 +-> clearings near roads, each with a day and an exact area = the truth
"""

# Lets annotations name types that are defined later.
from __future__ import annotations

# Circles and angles need sine and cosine.
import math

# Python's own generator gives the same numbers on every system and version.
import random

# Records keep the parts of the world together.
from dataclasses import dataclass

# Days are real calendar days, so months and years behave as in real reports.
from datetime import date, timedelta

# NumPy arrays let Shapely work on many shapes in one call.
import numpy as np

# Shapely owns the geometry operations.
import shapely

# One surface, and the common type of every shape.
from shapely import Polygon
from shapely.geometry.base import BaseGeometry  # Needed for shapes that may have several parts.

# The world is handed over in degrees, as a real supplier would do.
from .measure import Place, polygons
from .projection import DEGREES, HECTARE, Shapes, reproject  # Shared constants keep both sides in step.

# A flat map with true areas around our forest; it is not the projection of the pipeline, on purpose.
LOCAL = "+proj=laea +lat_0=-12 +lon_0=-54 +ellps=GRS80 +towgs84=0,0,0 +units=m +type=crs"
# The forest is 24 km wide and 18 km high.
WIDTH, HEIGHT = 24_000.0, 18_000.0
# Brazil counts deforestation from August to July, and so does this world.
FIRST_DAY = date(2025, 8, 1)
# One monitoring year.
DAYS = 365
# In forest areas of the Legal Amazon the law keeps 80% of a property as reserve.
RESERVE = 0.80
# Share of a year's clearings that start in each month, August first; most fall in the dry season.
SEASON = (16, 15, 9, 5, 3, 2, 2, 3, 5, 10, 14, 16)

# Processors differ in the last digits of a decimal number; one millimetre is far above that noise.
GRID = 0.001

# A shorter name for a position in metres.
type Point = tuple[float, float]


# Later steps depend on the first point of an outline, so that point must be the same on every computer.
def steady(shape: BaseGeometry) -> BaseGeometry:
    """Put a shape on a grid of one millimetre, with its parts and points in a fixed order."""
    # The grid removes the noise; normalize then sorts parts and chooses the first point.
    fixed: BaseGeometry = shapely.normalize(shapely.set_precision(shape, GRID))
    # Two processors now hold the same shape.
    return fixed


# The record of one real cut.
@dataclass(frozen=True)
class Clearing:
    """Ground that was really cleared, on a known day."""

    # Days after FIRST_DAY.
    day: int
    # Outline in metres on the local map.
    shape: BaseGeometry


# All that exists before any satellite looks at it.
@dataclass(frozen=True)
class World:
    """The forest, its borders and the truth."""

    # Water is never counted as cleared.
    river: BaseGeometry
    # Roads explain where the clearings are.
    roads: tuple[BaseGeometry, ...]
    # Three territories that cover everything and do not overlap.
    municipalities: dict[str, BaseGeometry]
    # Properties share borders; two of them overlap, as in real registries.
    properties: dict[str, BaseGeometry]
    # The part of each property that must stay as forest.
    reserves: dict[str, BaseGeometry]
    # Real cuts, in the order of their days.
    clearings: tuple[Clearing, ...]
    # Bare sand that looks like a clearing at low water.
    sandbanks: tuple[BaseGeometry, ...]

    # Every comparison in the study starts here.
    def truth(self, day: int) -> BaseGeometry:
        """Return all ground that was really cleared up to a day."""
        # Clearings do not overlap, so joining them loses nothing.
        return shapely.union_all([c.shape for c in self.clearings if c.day <= day])


# Straight lines would hide the errors that ragged edges cause.
def ragged(start: Point, end: Point, rough: float, depth: int, rng: random.Random) -> list[Point]:
    """Bend a line by moving its middle, again and again: a simple fractal. The end is left out."""
    # The recursion stops when the pieces are short enough.
    if depth == 0:
        # Only the start, so that joined lines do not repeat a point.
        return [start]
    # The two ends of this piece.
    (ax, ay), (bx, by) = start, end
    # A long piece moves more than a short one, which makes the shape look natural.
    move = rng.gauss(0, rough)
    # Sideways from the middle; the swapped differences turn the line by 90 degrees.
    middle = ((ax + bx) / 2 - (by - ay) * move, (ay + by) / 2 + (bx - ax) * move)
    # Both halves get the same treatment.
    return ragged(start, middle, rough, depth - 1, rng) + ragged(middle, end, rough, depth - 1, rng)


# A clearing with an exact area is what makes the truth known.
def blob(centre: Point, hectares: float, rng: random.Random) -> BaseGeometry:
    """Return a ragged shape around a centre, with exactly this many hectares."""
    # A few corners at uneven distances.
    corners = [(math.cos(a), math.sin(a)) for a in (2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / 7 for i in range(7))]
    # Uneven distances from the centre avoid a round shape.
    corners = [(x * r, y * r) for (x, y), r in zip(corners, [rng.uniform(0.6, 1.4) for _ in corners], strict=True)]
    # Every side becomes ragged.
    sides = [ragged(a, b, 0.13, 3, rng) for a, b in zip(corners, corners[1:] + corners[:1], strict=True)]
    # A ragged line may cross itself; the repair splits it and the largest piece is kept.
    pieces = polygons(np.array([shapely.make_valid(Polygon([p for side in sides for p in side]))], dtype=object))
    # The largest piece is the body of the clearing.
    body = max(pieces, key=shapely.area)
    # Area grows with the square of the size, so the scale is a square root.
    scale = math.sqrt(hectares * HECTARE / shapely.area(body))
    # Move and scale all points in one call.
    placed: BaseGeometry = shapely.transform(body, lambda rows: rows * scale + np.array(centre))
    # A ready clearing or sandbank.
    return placed


# Borders are drawn once and used by both neighbours, so no gap can appear between them.
def _municipalities(rng: random.Random) -> dict[str, BaseGeometry]:
    """Cut the rectangle in three territories with ragged borders."""
    # From the bottom to the top, a little left of the centre.
    spine = [*ragged((9_300, 0), (10_400, HEIGHT), 0.07, 6, rng), (10_400, HEIGHT)]
    # A second border starts in the middle of the first and goes to the right side.
    branch = [*ragged(spine[32], (WIDTH, 10_300), 0.06, 6, rng), (WIDTH, 10_300)]
    # The outer frame closes the shapes.
    frame = shapely.box(0, 0, WIDTH, HEIGHT).exterior
    # Joining the lines adds a point where they meet; polygonize then finds the closed areas.
    lines = shapely.union_all([frame, shapely.LineString(spine), shapely.LineString(branch)])
    # Three areas come out; sorting by the centre gives stable names.
    faces = sorted(polygons(np.array([shapely.polygonize([lines])], dtype=object)), key=lambda f: f.centroid.coords[0])
    # Invented codes: no real municipality is meant.
    return dict(zip(("M1", "M2", "M3"), faces, strict=True))


# A property is a bent grid cell; the reserve is the part far from the road.
def _properties(rng: random.Random) -> tuple[dict[str, BaseGeometry], dict[str, BaseGeometry]]:
    """Return properties that share borders, and the reserve of each one."""
    # Corner points are moved a little, and each is shared by up to four properties.
    corner = {
        # The frame itself stays straight; inner corners move up to 350 m.
        (i, j): (i * 4_000 + rng.uniform(-350, 350) * (0 < i < 6), j * 4_500 + rng.uniform(-350, 350) * (0 < j < 4))
        # Seven columns of points.
        for i in range(7)
        # Five rows of points.
        for j in range(5)
    }
    # Both results use the same names.
    whole: dict[str, BaseGeometry] = {}
    # The reserves are filled beside the properties.
    reserve: dict[str, BaseGeometry] = {}
    # Six by four gives twenty-four properties.
    for number, (i, j) in enumerate((i, j) for j in range(4) for i in range(6)):
        # Invented names, because no real property is used in this study.
        name = f"P{number + 1:02d}"
        # Roads run along rows 1 and 3, so the road side is the top for rows 0 and 2.
        road, back = (j + 1, j) if j % 2 == 0 else (j, j + 1)
        # Road side first, then the far side.
        a, b, c, d = corner[i, road], corner[i + 1, road], corner[i + 1, back], corner[i, back]
        # Four corners in order around the property.
        whole[name] = Polygon([a, b, c, d])
        # The open part is found by halving the range until its area is right.
        low, high = 0.0, 1.0
        # Thirty halvings give a precision far under one square metre.
        for _ in range(30):
            # Try the middle.
            cut = (low + high) / 2
            # Points on both sides at this fraction of the depth.
            left, right = [tuple(p + (q - p) * cut for p, q in zip(*pair, strict=True)) for pair in ((a, d), (b, c))]
            # The part beyond the cut is the reserve.
            reserve[name] = Polygon([left, right, c, d])
            # Too much reserve: cut deeper; too little: cut nearer to the road.
            low, high = (cut, high) if reserve[name].area > RESERVE * whole[name].area else (low, cut)
    # One registry entry reaches 500 m into its neighbour, as conflicting claims do.
    whole["P09"] = shapely.union(whole["P09"], shapely.intersection(whole["P10"], shapely.buffer(whole["P09"], 500)))
    # Names stay the same in both results.
    return whole, reserve


# The one function that builds everything, always in the same order.
def make_world(seed: int = 7, clearings: int = 64) -> World:
    """Return a whole forest with its truth."""
    # One generator for all steps makes the world repeatable.
    rng = random.Random(seed)
    # The river enters on the left and leaves on the right.
    bed = [*ragged((0, 13_600), (WIDTH, 4_200), 0.12, 7, rng), (WIDTH, 4_200)]
    # About 220 m of water.
    river = shapely.buffer(shapely.LineString(bed), 110)
    # Two roads across and one road down.
    lines = [((0, 4_500), (WIDTH, 4_500)), ((0, 13_500), (WIDTH, 13_500)), ((12_000, 0), (12_000, HEIGHT))]
    # Roads are nearly straight.
    roads = tuple(shapely.LineString([*ragged(a, b, 0.012, 5, rng), b]) for a, b in lines)
    # Nothing is cut outside the study area.
    frame = shapely.box(0, 0, WIDTH, HEIGHT)
    # Days are drawn by month, so the dry season gets more of them.
    starts = [month * 30.4 + rng.uniform(0, 30) for month in rng.choices(range(12), weights=SEASON, k=clearings)]
    # Water and earlier cuts cannot be cleared again.
    taken: BaseGeometry = river
    # The truth, in the order of time.
    cuts: list[Clearing] = []
    # Early cuts take their ground first.
    for day in sorted(int(s) for s in starts):
        # Most clearings begin at a road.
        road = rng.choice(roads)
        # A position along the road, then some distance to the side.
        spot = shapely.line_interpolate_point(road, rng.uniform(0.03, 0.97), normalized=True)
        # The distance is short, because a road makes the access easy.
        centre = (spot.x + rng.gauss(0, 900), spot.y + rng.gauss(0, 900))
        # Many small cuts and few large ones, between 0.6 and 260 hectares.
        size = min(260.0, max(0.6, rng.lognormvariate(2.4, 1.5)))
        # Only the part on free ground inside the study area.
        shape = steady(shapely.difference(shapely.intersection(blob(centre, size, rng), frame), taken))
        # A cut that fell on taken ground does not exist.
        if shape.area > 0:
            # Its area is exact, because we drew it.
            cuts.append(Clearing(day, shape))
            # This ground cannot be cleared again.
            taken = shapely.union(taken, shape)
    # Three sandbanks at the edge of the river, which no one has cleared.
    banks = [blob((x + 60, y + 100), rng.uniform(4, 11), rng) for x, y in (bed[20], bed[62], bed[101])]
    # They must not touch a real cut, or truth and false alarm would mix.
    sand = tuple(steady(shapely.difference(bank, shapely.union_all([c.shape for c in cuts]))) for bank in banks)
    # Properties and reserves are made together.
    whole, reserve = _properties(rng)
    # The record is complete.
    return World(steady(river), roads, _municipalities(rng), whole, reserve, tuple(cuts), sand)


# The pipeline must receive what a supplier sends: degrees, not our private metres.
def to_degrees(shapes: list[BaseGeometry]) -> Shapes:
    """Return shapes of the local map in degrees."""
    # The centre of the local map is moved to the middle of the forest.
    centred = shapely.transform(np.array(shapes, dtype=object), lambda rows: rows - np.array([WIDTH / 2, HEIGHT / 2]))
    # Long straight sides get more points, or they would change shape on the next map.
    return reproject(np.asarray(shapely.segmentize(centred, 250), dtype=object), LOCAL, DEGREES)


# The measurement takes places, not raw shapes.
def as_places(shapes: dict[str, BaseGeometry]) -> list[Place]:
    """Return named shapes as places in degrees."""
    # Names and shapes stay in the same order.
    return [Place(name, shape) for name, shape in zip(shapes, to_degrees(list(shapes.values())), strict=True)]


# Reports speak of dates, the synthetic world speaks of day numbers.
def calendar(day: int) -> date:
    """Return the date of a day number."""
    # Day 0 is the first day of the monitoring year.
    return FIRST_DAY + timedelta(days=day)
