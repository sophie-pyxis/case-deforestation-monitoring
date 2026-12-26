"""Watch the synthetic forest with two satellites that see it with clouds, blur and small shifts.

What it does: passes over the forest, hides what the clouds cover, and reports new clearings.
Who calls it: experiments.py.
What it returns: a list of `Sighting`; the satellites know nothing about the truth or each other.

    truth on this day -> minus clouds -> blur and shift -> minus what this satellite already sent
                                                                        |
                                                                        +-> alerts of this pass
"""

# Lets annotations name types that are defined later.
from __future__ import annotations

# The same seed always gives the same clouds.
import random

# Records keep the facts of a sensor or a sighting together.
from dataclasses import dataclass

# NumPy arrays let Shapely work on many shapes in one call.
import numpy as np

# Shapely owns the geometry operations; affinity moves a shape.
import shapely
import shapely.affinity  # Moves an image by the position error.

# The common type of every shape.
from shapely.geometry.base import BaseGeometry

# Only surfaces can be alerts.
from .measure import polygons

# The hectare is defined once for the whole project.
from .projection import HECTARE

# The forest and its size.
from .world import DAYS, HEIGHT, WIDTH, World, steady

# Share of the sky that is cloudy in each month, August first; invented, with a wet season in the middle.
CLOUD = (0.15, 0.25, 0.45, 0.60, 0.72, 0.78, 0.78, 0.72, 0.58, 0.35, 0.18, 0.12)
# Distance between cloud centres in metres.
CLOUD_STEP = 2_000.0
# Days on which the river is low and the sand is dry.
LOW_WATER = range(20, 75)


# The facts that make two satellites draw the same clearing in different ways.
@dataclass(frozen=True)
class Sensor:
    """One satellite system."""

    # Appears in the id of each alert.
    name: str
    # Days between two passes.
    revisit: int
    # Day of the first pass.
    first: int
    # Typical position error in metres.
    shift: float
    # Details smaller than this many metres are lost.
    blur: float


# What an analyst receives.
@dataclass(frozen=True)
class Sighting:
    """One polygon sent by one satellite on one day."""

    # Satellite, day and number, for example A-112-3.
    id: str
    # Day of the image, after FIRST_DAY.
    day: int
    # Outline in metres on the local map, with the errors of the satellite.
    shape: BaseGeometry


# Invented sensors: the values are of the size that public 10 m and 30 m imagery would give.
SENSORS = (
    # Finer and more frequent.
    Sensor("A", revisit=16, first=6, shift=10.0, blur=15.0),
    # Coarser, and between the passes of the first one.
    Sensor("B", revisit=23, first=15, shift=22.0, blur=35.0),
)


# Clouds hide a clearing for weeks in the wet season, which is a real cause of late alerts.
def clouds(day: int, rng: random.Random) -> BaseGeometry:
    """Return the clouds of one pass."""
    # The month decides how much of the sky is covered.
    share = CLOUD[min(11, int(day / 30.42))]
    # Centres on a grid, each one present or not.
    centres = [
        # A random step to the side hides the grid.
        (x * CLOUD_STEP + rng.uniform(-500, 500), y * CLOUD_STEP + rng.uniform(-500, 500), rng.uniform(1_000, 1_600))
        # One centre more than the width needs, so the edges are covered too.
        for x in range(int(WIDTH / CLOUD_STEP) + 1)
        # The same for the height.
        for y in range(int(HEIGHT / CLOUD_STEP) + 1)
        # This cell is cloudy with the probability of the month.
        if rng.random() < share
    ]
    # Overlapping circles join in larger clouds.
    return shapely.union_all([shapely.buffer(shapely.Point(x, y), radius, quad_segs=6) for x, y, radius in centres])


# One satellite, one year.
def watch(world: World, sensor: Sensor, rng: random.Random, clear_sky: bool = False) -> list[Sighting]:
    """Return every alert that this satellite sends in a year."""
    # The satellite remembers what it sent, and sends only what is new.
    sent: BaseGeometry = shapely.Polygon()
    # Alerts in the order of time.
    alerts: list[Sighting] = []
    # One round for each pass.
    for day in range(sensor.first, DAYS, sensor.revisit):
        # The clouds are drawn even for a clear sky, so both runs use the same random numbers.
        sky = clouds(day, rng)
        # Every image lands a few metres away from its true position.
        shift = rng.gauss(0, sensor.shift), rng.gauss(0, sensor.shift)
        # Dry sand has the same colour as bare soil.
        sand = list(world.sandbanks) if day in LOW_WATER else []
        # All bare ground on this day.
        bare = shapely.union_all([world.truth(day), *sand])
        # Without clouds everything is visible.
        visible = bare if clear_sky else shapely.difference(bare, sky)
        # Small details are lost; simplify starts at the first point, so the shape must be steady.
        blurred = shapely.make_valid(shapely.simplify(steady(visible), sensor.blur))
        # The whole image moves together.
        seen = shapely.affinity.translate(blurred, *shift)
        # Edges that moved leave thin strips here: these are the sliver polygons.
        new = polygons(np.array([steady(shapely.difference(steady(seen), sent))], dtype=object))
        # A satellite cannot see less than about one tenth of a hectare.
        found = [part for part in new if shapely.area(part) >= 0.1 * HECTARE]
        # Each separate part is one alert.
        alerts += [Sighting(f"{sensor.name}-{day}-{n}", day, part) for n, part in enumerate(found)]
        # Remember what was sent.
        sent = steady(shapely.union_all([sent, *found]))
    # The list is ready for the analyst.
    return alerts


# Both satellites together, as a monitoring centre receives them.
def watch_all(world: World, seed: int = 21, clear_sky: bool = False) -> list[Sighting]:
    """Return the alerts of all satellites, ordered by day."""
    # Each satellite gets its own numbers, so changing one does not change the other.
    lists = [watch(world, sensor, random.Random(f"{seed}{sensor.name}"), clear_sky) for sensor in SENSORS]
    # The day is what an analyst sorts by; the id makes the order stable.
    return sorted((alert for alerts in lists for alert in alerts), key=lambda alert: (alert.day, alert.id))
