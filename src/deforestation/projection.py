"""Move shapes between coordinate systems, and measure hectares on a map where areas are true.

What it does: refuses unknown systems, checks the location, bends long edges, then projects.
Who calls it: measure.py for the real result; experiments.py to show what other maps would say.
What it returns: arrays of shapes, or hectares as a number.

    any system -> bend edges -> degrees (SIRGAS 2000) -> inside Brazil? -> equal-area metres
                                                             |
                                                             +-- no: OutsideAreaError
"""

# Lets annotations name types without importing them at run time.
from __future__ import annotations

# Opening a transformation is slow, so each one is kept after its first use.
from functools import lru_cache

# Any stands for the inside of a shape array, which NumPy cannot describe.
from typing import Any

# NumPy holds the coordinates, so thousands of points move in one call.
import numpy as np

# Shapely owns the geometry operations.
import shapely

# pyproj is the Python door to PROJ, the reference library for coordinate systems.
from pyproj import CRS, Geod, Transformer
from pyproj.exceptions import CRSError, ProjError  # Raised for a wrong code and for a failed move.

# The errors of this project carry the advice for the reader.
from .errors import OutsideAreaError, UnknownCrsError

# A shorter name for "NumPy array whose items are shapes".
type Shapes = np.ndarray[Any, np.dtype[np.object_]]
# A shorter name for "NumPy array of decimal numbers".
type Numbers = np.ndarray[Any, np.dtype[np.float64]]

# SIRGAS 2000 in degrees is the official geodetic system of Brazil.
DEGREES = "EPSG:4674"
# Brazil Albers keeps areas true everywhere, and is a published code that anyone can check.
EQUAL_AREA = "EPSG:10857"
# One hectare is a square of 100 m by 100 m.
HECTARE = 10_000.0
# At this spacing a bent edge stays within centimetres of the true line.
STEP_DEGREES = 0.01
# The same idea for systems in metres: about one kilometre.
STEP_METRES = 1_000.0
# A degree is about this long at the equator; people who measure in degrees multiply by it.
METRES_PER_DEGREE = 111_320.0
# The Earth as an ellipsoid: a second ruler that uses no map at all.
EARTH = Geod(ellps="GRS80")


# Kept in memory, because the same pair of systems is used for every layer.
@lru_cache(maxsize=32)
def _move(source: str, target: str) -> Transformer:
    """Return the transformation between two systems."""
    # Ballpark moves ignore the change of datum and shift old maps by tens of metres in silence.
    return Transformer.from_crs(source, target, always_xy=True, allow_ballpark=False)


# The only place where coordinates change, so the axis order is decided once.
def reproject(shapes: Shapes, source: str, target: str) -> Shapes:
    """Move the points of the shapes from one system to another."""
    # Longitude comes first on both sides, whatever the code itself says.
    move = _move(source, target)

    # Shapely calls this with one row per point.
    def points(rows: Numbers) -> Numbers:
        """Return the moved points in the same order."""
        # errcheck stops the run when a point cannot be moved, instead of returning infinity.
        return np.column_stack(move.transform(rows[:, 0], rows[:, 1], errcheck=True))

    # The function is applied to all points of all shapes together.
    return np.asarray(shapely.transform(shapes, points), dtype=object)


# Every layer enters through here, so no shape can skip a check.
def to_equal_area(shapes: Shapes, source: str | None) -> Shapes:
    """Return the shapes in equal-area metres, or stop with a reason."""
    # A guess here would move the map and nobody would notice.
    if not source:
        # The advice is part of the message.
        raise UnknownCrsError("the layer has no coordinate system: ask the source, do not guess")
    # A misspelt code must not look like a bug in this program.
    try:
        # Degrees and metres need a different spacing between points.
        in_degrees = CRS.from_user_input(source).is_geographic
    # PROJ does not know this code.
    except CRSError as error:
        # Keep the original message as the cause.
        raise UnknownCrsError(f"unknown coordinate system: {source!r}") from error
    # Nothing to move and nothing to check; an empty layer has no box around it.
    if not shapes.size:
        # The caller gets an empty layer back.
        return shapes
    # A border along a parallel is a curve on the map; with two end points it would be a straight cut.
    bent = shapely.segmentize(shapes, STEP_DEGREES if in_degrees else STEP_METRES)
    # A point that PROJ cannot move is as wrong as a point in the sea.
    try:
        # Degrees first, because the limits of Brazil are published in degrees.
        degrees = reproject(np.asarray(bent, dtype=object), source, DEGREES)
    # The usual causes are swapped axes and a wrong code.
    except ProjError as error:
        # Both possible causes are named.
        raise OutsideAreaError("coordinates cannot be moved: check the axis order and the code") from error
    # The registry says where the projection is valid.
    area = CRS.from_user_input(EQUAL_AREA).area_of_use
    # The registry has this entry; the test here satisfies the type checker.
    if area is None:  # pragma: no cover - the entry exists wherever the code exists
        # Without limits there is no protection.
        raise OutsideAreaError("the projection has no published limits")
    # One box around all shapes is enough to find a shape that is far away.
    west, south, east, north = shapely.total_bounds(degrees)
    # Swapped axes always fail here, because no longitude of Brazil is also one of its latitudes.
    if west < area.west or south < area.south or east > area.east or north > area.north:
        # Show the numbers, because swapped axes are easy to recognise by eye.
        box = f"{west:.2f}, {south:.2f}, {east:.2f}, {north:.2f}"
        # Name the two usual causes.
        raise OutsideAreaError(f"shapes at [{box}] are outside Brazil: swapped axes, or the 180 degree meridian?")
    # Now the area of a shape is the area on the ground.
    return reproject(degrees, DEGREES, EQUAL_AREA)


# An independent ruler: it finds a wrong projection that the first ruler cannot see.
def ellipsoid_hectares(shapes: Shapes) -> float:
    """Measure shapes given in degrees on the ellipsoid, without a map."""
    # The sign only tells the direction of the points, so it is removed.
    return sum(abs(float(EARTH.geometry_area_perimeter(shape)[0])) for shape in shapes) / HECTARE


# Used only to show the error of each choice, never for the published number.
def hectares_on(shapes: Shapes, code: str) -> Numbers:
    """Measure shapes given in degrees on the map with this code; an empty code means raw degrees."""
    # Some people multiply square degrees by a constant; this repeats that mistake on purpose.
    if not code:
        # The width of a degree shrinks away from the equator, and this formula ignores it.
        return np.asarray(shapely.area(shapes)) * METRES_PER_DEGREE**2 / HECTARE
    # Any other choice is a normal projection.
    return np.asarray(shapely.area(reproject(shapes, DEGREES, code))) / HECTARE
