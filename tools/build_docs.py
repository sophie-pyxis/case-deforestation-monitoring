"""Draw every figure of this repository and write the interactive page.

What it does: reads the measured results and the texts, draws the figures, and fills the page.
Who calls it: `python tasks.py docs`; tests/test_docs.py calls build() and compares it with the files.
What it returns: build() returns {path: text} for one language; main() writes those files.

    results.json + world.json + texts.json + src/ -> figures -> page -> docs/img/ + two pages
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# Results and texts are kept as JSON.
import json

# The river and the clearing of the hero need circles and waves.
import math

# The hero needs the same trees on every run.
import random

# Marks inside a sentence are found by their brackets.
import re

# Formatter can change the numbers inside a sentence.
import string

# Paths work the same on all systems.
from pathlib import Path

# The results hold values of several types.
from typing import Any

# The template that turns the parts into one page.
import page

# Finds which trees stand in the river or in the clearing.
import shapely

# The current language and the dictionary.
import words

# The engine that refuses unreadable figures, and its colours.
from figures import INK, KINDS, Figure, sequence

# The close-up figures draw the real shapes of the study.
from deforestation.experiments import REFERENCE_MIN
from deforestation.projection import HECTARE  # Areas of shapes come in square metres.
from deforestation.satellite import Sighting, watch_all  # The same alerts as in the study.
from deforestation.world import World, make_world  # The same forest as in the study.

# Every path starts at the repository.
ROOT = Path(__file__).resolve().parents[1]
# The parts of the page that are written by hand.
SITE = ROOT / "docs" / "site"
# The public address of the code.
REPO = "https://github.com/sophie-pyxis/case-deforestation-monitoring"
# All sentences live in one file, so an editor can work on them without touching code.
TEXTS: dict[str, Any] = json.loads((SITE / "texts.json").read_text(encoding="utf-8"))

# A shorter name for the dictionary of results.
type Results = dict[str, Any]
# A shorter name for a list of positions.
type Points = list[tuple[float, float]]


# Brazilian readers write 1.732,5 where British readers write 1,732.5.
class Numbers(string.Formatter):
    """Fill a sentence and exchange the separators of its numbers."""

    # string.Formatter calls this for every mark of the sentence.
    def format_field(self, value: Any, format_spec: str) -> str:
        """Return one value as Brazilian text."""
        # The normal English form comes first.
        text = str(super().format_field(value, format_spec))
        # Dates and names have no separators to exchange.
        return text.translate(str.maketrans(",.", ".,")) if isinstance(value, int | float) else text


# One sentence, two languages, and the numbers are written only once.
def fill(text: str, **values: Any) -> str:
    """Return an English sentence with its numbers, and teach the dictionary its translation."""
    # Drawings are always written in English; the engine translates them.
    english = text.format(**values)
    # The dictionary holds the sentence with marks, so new results need no new translation.
    if words.current == "pt-BR":
        # A mark alone, or a mark with "ha", has no words to translate.
        bare = words.NUMBER.fullmatch(re.sub(r"\{[^}]*\}", "1", text))
        # The same numbers go into the Portuguese sentence.
        words.learn(english, Numbers().vformat(text if bare else words.say(text), (), values))
    # The key for the translation.
    return english


# Every figure starts here, so none can miss its title, key or description.
def start(name: str, height: float, **values: float | str) -> Figure:
    """Return an empty figure whose texts hold the measured values."""
    # Four texts: the finding, the kind of figure, how to read it, and what it shows in words.
    title, kind, how, alt = (fill(text, **values) for text in TEXTS["figures"][name])
    # The engine adds frame and key.
    return Figure(name, title, kind, how, alt, height=height)


# SVG paths are written the same way everywhere.
def line(points: Points) -> str:
    """Return points as the start of an SVG path."""
    # One decimal is finer than a pixel.
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)


# The banks follow one curve that gets wider as it comes nearer.
def river() -> tuple[Points, Points]:
    """Return the middle of the river and its outline."""
    # Forty steps from the horizon to the front.
    steps = [index / 40 for index in range(41)]
    # The curve swings more in the front, as perspective asks.
    middle = [(545 + 95 * math.sin(t * 7.2) * (0.25 + t), 168 + 302 * t) for t in steps]
    # Half of the width at each step.
    wide = [3 + 40 * t * t for t in steps]
    # Down on the left side.
    left = [(x - w, y) for (x, y), w in zip(middle, wide, strict=True)]
    # Back on the right side.
    right = [(x + w, y) for (x, y), w in zip(middle, wide, strict=True)]
    # The outline goes around both banks.
    return middle, left + right[::-1]


# The canopy is what makes the scene a forest and not a diagram.
def trees(free: Any, rng: random.Random) -> list[str]:
    """Return tree crowns from the horizon to the front, outside the open ground."""
    # Near trees are drawn later, so they cover far trees.
    crowns: list[str] = []
    # Twenty-three rows of trees.
    for row in range(23):
        # Rows are closer together near the horizon.
        depth = (row / 22) ** 1.5
        # Near trees are larger.
        size, level = 5 + 17 * depth, 172 + 292 * depth
        # Neighbouring crowns overlap a little.
        for column in range(int(744 / (size * 1.55)) + 1):
            # A random step hides the grid.
            x = 16 + column * size * 1.55 + rng.uniform(-4, 4)
            # The step grows with the size of the tree.
            y = level + rng.uniform(-3, 3) * (1 + depth)
            # Many greens make a real canopy.
            green = rng.choice(("#0c3b2a", "#0f4a33", "#0a3226", "#14573a", "#0d4438"))
            # Leave river and clearing open.
            if free.distance(shapely.Point(x, y)) < size * 0.62:
                # No tree grows here.
                continue
            # The dark crown.
            crowns.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{size:.1f}" fill="{green}" stroke="#04140f"/>')
            # The moon stands on the left, so the light does too.
            light = f'cx="{x - size * 0.28:.0f}" cy="{y - size * 0.32:.0f}" r="{size * 0.46:.1f}"'
            # A soft spot of light gives the crown its volume.
            crowns.append(f'<circle {light} fill="#3fae7d" fill-opacity=".28"/>')
    # Ready for the scene.
    return crowns


# The scene at the top belongs to this case only.
def hero(r: Results) -> Figure:
    """Draw a satellite that scans a clearing in a forest at night."""
    # The two numbers of the title.
    f = start("hero", 470, added=r["choices"]["added_ha"], truth=r["truth_ha"])
    # One generator keeps the file the same on every run.
    rng = random.Random(4)
    # Stars are collected as text.
    stars: list[str] = []
    # Seventy stars in the upper part.
    for index in range(70):
        # A third of the stars twinkle, so the sky lives but stays quiet.
        style = f'class="twinkle" style="animation-delay:-{index % 7 * 0.6:.1f}s"' if index % 3 == 0 else ""
        # Position and size are random.
        spot = f'cx="{rng.uniform(20, 740):.0f}" cy="{rng.uniform(4, 140):.0f}" r="{rng.uniform(0.6, 1.7):.1f}"'
        # One small circle for each star.
        stars.append(f'<circle {style} {spot} fill="#e8f7ff"/>')
    # Water first, because trees must leave it open.
    middle, banks = river()
    # Thirty-four corners around the clearing.
    turns = [2 * math.pi * index / 34 for index in range(34)]
    # The clearing is a ragged ellipse, flat because we look from the side.
    hole = [
        # Each corner lies a little inside or outside of the ellipse.
        (255 + rng.uniform(118, 162) * math.cos(a), 318 + rng.uniform(53, 71) * math.sin(a))
        # Once around the middle.
        for a in turns
    ]
    # Stumps show that this ground was cut.
    spots = ((180, 300), (225, 340), (270, 296), (318, 330), (240, 316), (345, 306), (200, 326))
    # A small circle for each stump.
    stumps = [f'<circle cx="{x}" cy="{y}" r="3.4" fill="#f5deb3" stroke="#6d3216"/>' for x, y in spots]
    # Trees keep a small distance from the open ground.
    free = shapely.union_all([shapely.make_valid(shapely.Polygon(shape)).buffer(3) for shape in (banks, hole)])
    # The dots of the engine stop with the motion switch.
    lights = "".join(Figure._dot(line(middle), "#e0fbff", 12, delay) for delay in (0, 6))
    # The fixed parts of the scene are written by hand.
    scene = (SITE / "hero.svg").read_text(encoding="utf-8")
    # The parts that this function made.
    parts = {"STARS": "".join(stars), "RIVER": line(banks), "CLEARING": line(hole), "LIGHTS": lights}
    # Two more parts, in the order of the scene.
    parts |= {"STUMPS": "".join(stumps), "TREES": "".join(trees(free, rng))}
    # Each mark is replaced by its part.
    for name, text in parts.items():
        # The marks have double brackets, which SVG never uses.
        scene = scene.replace("{{" + name + "}}", text)
    # The whole scene is one drawing.
    f.raw(scene)
    # Ready to be checked and written.
    return f


# Who is around the system, and who decides.
def context(r: Results) -> Figure:
    """Draw the people and systems around the measurement."""
    # Vertical, for phones.
    f = start("context", 440)
    # The suppliers are outside of our control.
    f.box("alerts", 60, 10, 260, 74, "external", "Satellite alerts", "outline and day of the image", icon="cloud")
    # The second supplier.
    f.box("borders", 440, 10, 260, 74, "external", "Border registries", "municipalities, properties", icon="layers")
    # The system in the middle.
    f.box("core", 220, 170, 320, 84, "core", "Deforestation measurement", "each hectare once", "shield", True)
    # The reader of the report.
    f.box("analyst", 40, 340, 250, 84, "person", "Analyst", "chooses rules, explains the error", icon="person")
    # Those who can really confirm.
    f.box("field", 470, 340, 250, 84, "person", "Field team", "sees the ground", icon="person")
    # Alerts come in on the left side.
    f.arrow("alerts", "core", "outlines", in_at=0.2)
    # Borders come in on the right side.
    f.arrow("borders", "core", "borders", in_at=0.8)
    # The report goes to a person, not to a court.
    f.arrow("core", "analyst", "report", out_at=0.2, via=300)
    # An alert is a question.
    f.arrow("analyst", "field", "please verify", out="right", into="left")
    # The engine checks the layout when the file is written.
    return f


# The size of each mistake, side by side, is the summary of the case.
def budget(r: Results) -> Figure:
    """Draw the hectares that each wrong choice adds or removes."""
    # Short names for the parts of the results.
    c, d, maps_ha = r["choices"], r["delay"], r["choices"]["projection_ha"]
    # The value that all choices are compared with.
    base = c["reference_ha"]
    # A delay is an error only on a date, so the label holds the date.
    clouds = fill("Clouds, on {date}", date=d["worst_date"])
    # Name, distance from the reference, and colour.
    rows = [
        ("Every alert added", c["added_ha"] - base, "risk"),  # The satellites overlap in space and time.
        ("Only alerts of 25 ha or more", r["minimum"][-1]["reported"] - base, "risk"),  # Small cuts are lost.
        ("Whole alert to each neighbour", c["whole_ha"] - base, "risk"),  # Border areas count on both sides.
        ("No minimum size", c["no_minimum_ha"] - base, "source"),  # Thin strips along the edges.
        ("Web Mercator", maps_ha["Web Mercator"], "app"),  # The map of web pages.
        (clouds, -d["cloud_gap_ha"], "external"),  # A delay, not a permanent loss.
        ("Square degrees", maps_ha["Square degrees"], "app"),  # No projection at all.
        ("Overlapping properties", c["shared_ha"], "source"),  # Two owners for the same ground.
        ("UTM zone 23 instead of 22", maps_ha["UTM zone 23"], "app"),  # The neighbour zone.
    ]
    # The height follows the number of rows.
    f = start("budget", 20 + 34 * len(rows), percent=100 * (c["added_ha"] / base - 1), base=base)
    # The sign stays in the text, the length shows the size.
    shown = [(name, value, f"{value:+,.0f} ha", kind) for name, value, kind in rows]
    # Longest names need 250 pixels.
    f.bars(20, 8, 720, shown, label_width=250)
    # The engine checks the layout when the file is written.
    return f


# A map says more about the data than a table of columns.
def forest(r: Results, site: Results) -> Figure:
    """Draw the synthetic forest with its truth and its alerts."""
    # The number of cuts and the truth.
    f = start("forest", 550, count=r["clearings"], truth=r["truth_ha"])
    # The layers of the page are reused, so page and figure show the same shapes.
    m = site["map"]

    # Many shapes with one look.
    def layer(paths: list[str], look: str) -> None:
        """Draw paths with the same attributes."""
        # One path element for each shape.
        f.raw("".join(f'<path d="{d}" {look}/>' for d in paths))

    # Everything is drawn in map units and scaled once.
    f.raw('<g transform="translate(20 4) scale(.3)"><rect width="2400" height="1800" fill="#0a1a13"/>')
    # Reserves are quiet green surfaces.
    layer(m["reserves"], 'fill="#4ade80" fill-opacity=".09"')
    # Thin lines for the properties.
    layer(m["properties"], 'fill="none" stroke="#5f7469" stroke-width="3"')
    # Water lies over the properties, as in nature.
    layer([m["river"]], 'fill="#2b7da6"')
    # Roads explain where the cuts are.
    layer([m["roads"]], 'fill="#b39d7c"')
    # Only alerts that the reference counts.
    layer([d for _, size, d in m["alerts"] if size >= REFERENCE_MIN], 'fill="#fb923c" fill-opacity=".6"')
    # The truth is a line that breathes slowly.
    layer([d for _, d in m["truth"]], 'class="wave" fill="none" stroke="#6ee7b7" stroke-width="7"')
    # Borders decide who gets the hectares, so they lie on top.
    layer(m["municipalities"], 'fill="none" stroke="#fff" stroke-width="6" stroke-dasharray="22 14"')
    # Close the scaled group.
    f.raw("</g>")
    # The engine checks the layout when the file is written.
    return f


# The order of the steps is the main design decision.
def pipeline(r: Results) -> Figure:
    """Draw the steps from files to report."""
    # Tall and narrow, for phones.
    f = start("pipeline", 700)
    # The step above the current one.
    above = ""
    # One row for each step of the text file.
    for index, (name, kind, label, sub, icon, stop) in enumerate(TEXTS["steps"]):
        # Rows have a fixed distance.
        y = 8 + index * 86
        # The rules of the case have a thicker frame.
        f.box(name, 30, y, 370, 60, kind, label, sub, icon=icon, focus=kind == "core")
        # Only some steps can stop the run.
        if stop:
            # The reason for the stop.
            f.box(f"{name}-stop", 500, y + 6, 240, 48, "risk", stop, icon="warning")
            # Dashed, because it is not the normal way.
            f.arrow(name, f"{name}-stop", "stop", out="right", into="left", kind="risk", dashed=True)
        # The first step has nothing above it.
        if above:
            # The normal way goes straight down.
            f.arrow(above, name)
        # The next step joins here.
        above = name
    # The result, in gold like all published things.
    f.box("report", 30, 622, 370, 66, "gold", "Report", "total, outside, shared, dropped, repaired", icon="chart")
    # The last step leads to it.
    f.arrow(above, "report")
    # The engine checks the layout when the file is written.
    return f


# Real shapes convince more than rectangles.
def zoom(f: Figure, shapes: list[Any], window: Points, corner: tuple[float, float], side: float, look: str) -> None:
    """Draw shapes of the local map inside a square of the figure."""
    # Top left corner and size on the ground, in metres.
    (west, north), (ground, _) = window
    # Pixels for each metre.
    scale = side / ground
    # Several shapes may have several parts.
    parts = [part for shape in shapes for part in shapely.get_parts(shape)]
    # Holes are rings too.
    rings = [ring for part in parts for ring in (part.exterior, *part.interiors)]
    # The vertical axis is turned, because screens count downwards.
    placed = [[(corner[0] + (x - west) * scale, corner[1] + (north - y) * scale) for x, y in r.coords] for r in rings]
    # The rule evenodd leaves the holes open.
    f.raw(f'<path d="{"".join(line(ring) + "Z" for ring in placed)}" fill-rule="evenodd" {look}/>')


# One real cut from the study, with the alerts of both satellites.
def example(world: World, alerts: list[Sighting]) -> tuple[Any, list[Sighting], Points]:
    """Return a cut, its alerts, and the window around it."""
    # A cut of middle size shows edges and overlap well.
    cut = min(world.clearings, key=lambda c: abs(c.shape.area / HECTARE - 48)).shape
    # Everything that was reported there during the year.
    near = [a for a in alerts if a.shape.intersects(cut.buffer(30))]
    # The box around the cut.
    west, south, east, north = cut.bounds
    # A square with some space around the cut.
    size = max(east - west, north - south) + 160
    # The cut stays in the middle of the window.
    return cut, near, [((west + east - size) / 2, (south + north + size) / 2), (size, size)]


# The largest mistake, shown on one clearing.
def double(world: World, alerts: list[Sighting]) -> Figure:
    """Draw one clearing as two overlapping reports and as one area."""
    # Real shapes of the study.
    cut, near, window = example(world, alerts)
    # Only alerts that count in the reference.
    kept = [a for a in near if a.shape.area >= REFERENCE_MIN * HECTARE]
    # The same ground, once.
    joined = shapely.union_all([a.shape for a in kept])
    # The number of a naive report.
    added = sum(a.shape.area for a in kept) / HECTARE
    # The three areas go into the title and the key.
    f = start("double", 390, added=added, joined=joined.area / HECTARE, cut=cut.area / HECTARE)
    # The bad side.
    f.text(190, 20, fill("Added: {ha:.0f} ha", ha=added), 15, KINDS["risk"], True, "middle")
    # The good side.
    f.text(570, 20, fill("Joined: {ha:.0f} ha", ha=joined.area / HECTARE), 15, KINDS["core"], True, "middle")
    # The two satellites have their own colours.
    for sensor, colour in (("A", KINDS["source"]), ("B", KINDS["data"])):
        # The alerts of this satellite.
        shapes = [a.shape for a in kept if a.id.startswith(sensor)]
        # Half transparent, so the overlap is visible.
        look = f'class="wave" fill="{colour}" fill-opacity=".38" stroke="{colour}" stroke-width="2"'
        # Both lie on the left square.
        zoom(f, shapes, window, (20, 36), 340, look)
    # One surface with one outline.
    look = f'fill="{KINDS["core"]}" fill-opacity=".35" stroke="{KINDS["core"]}" stroke-width="2.4"'
    # The result of the join is on the right.
    zoom(f, [joined], window, (400, 36), 340, look)
    # The engine checks the layout when the file is written.
    return f


# Slivers are hard to imagine without a picture.
def slivers(r: Results, world: World, alerts: list[Sighting]) -> Figure:
    """Draw the thin strips that small position errors leave along an edge."""
    # Results of the choices.
    c = r["choices"]
    # The number of small alerts and of all alerts.
    small, count = c["under_one_ha_alerts"], c["no_minimum_alerts"]
    # The share and the price go into the texts.
    f = start("slivers", 440, percent=100 * small / count, extra=c["no_minimum_ha"] - c["reference_ha"])
    # Real shapes of the study.
    cut, near, window = example(world, alerts)
    # The strips of all passes.
    strips = [a.shape for a in near if a.shape.area < HECTARE]
    # The true cut is a quiet surface.
    look = f'fill="{KINDS["core"]}" fill-opacity=".10" stroke="{KINDS["core"]}" stroke-width="1.6"'
    # One large square on the left.
    zoom(f, [cut], window, (20, 10), 420, look)
    # A line around each strip keeps it visible.
    look = f'class="wave" fill="{KINDS["app"]}" stroke="{KINDS["app"]}" stroke-width="2"'
    # The strips lie over the cut.
    zoom(f, strips, window, (20, 10), 420, look)
    # Hectares of these strips.
    here = sum(strip.area for strip in strips) / HECTARE
    # The number of strips in this window.
    count_here = fill("{n} strips here", n=len(strips))
    # The hectares that they add.
    in_total = fill("{ha:.1f} ha in total", ha=here)
    # What the reader sees, in numbers.
    f.box("here", 470, 60, 270, 74, "app", count_here, in_total)
    # The numbers of the whole forest.
    f.box("all", 470, 170, 270, 74, "source", fill("{n} of {all} alerts", n=small, all=count), "are smaller than 1 ha")
    # The price of the remedy.
    f.box("price", 470, 280, 270, 90, "risk", "The remedy has a price", "a minimum size also hides small real cuts")
    # The engine checks the layout when the file is written.
    return f


# The central trap of the case.
def minimum(r: Results) -> Figure:
    """Draw missed and false hectares against the minimum size."""
    # The size with the total nearest to the truth.
    best = nearest(r)
    # Both errors together, which the total hides.
    values = {"best": best["minimum"], "wrong": best["missed"] + best["false"], "reported": best["reported"]}
    # The trap goes into the title.
    f = start("minimum", 390, truth=r["truth_ha"], **values)
    # Round numbers under the plot.
    across = [(x / 25, str(x)) for x in range(0, 26, 5)]
    # Round numbers beside the plot.
    up = [(y / 450, str(y)) for y in range(0, 451, 90)]
    # The plot area.
    f.axes(70, 40, 650, 290, across, up, "smallest alert that counts (ha)", "hectares")
    # Missed ground grows and false ground falls.
    for name, kind in (("missed", "risk"), ("false", "app")):
        # The points of this error.
        points = [(p["minimum"], p[name]) for p in r["minimum"]]
        # Both lines share one scale.
        f.line(70, 40, 650, 290, points, kind, (0, 25), (0, 450))
    # The place where the total looks right.
    x, y = 70 + 650 * best["minimum"] / 25, 330 - 290 * best["missed"] / 450
    # A ring around the crossing.
    f.raw(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="13" fill="none" stroke="{KINDS["gold"]}" stroke-width="3"/>')
    # Names beside the lines need no legend.
    f.text(530, 150, "missed", 14, KINDS["risk"], True, "end")
    # The second name stands over the falling line.
    f.text(90, 150, "never cleared", 14, KINDS["app"], True)
    # The name of the trap.
    f.text(x, y - 40, "the errors cancel here", 14, KINDS["gold"], True, "middle")
    # The engine checks the layout when the file is written.
    return f


# The figure, the card and the README speak of the same point.
def nearest(r: Results) -> dict[str, float]:
    """Return the minimum size whose total is nearest to the truth."""
    # The distance has no sign here.
    best: dict[str, float] = min(r["minimum"], key=lambda point: abs(point["reported"] - r["truth_ha"]))
    # One line of the measured curve.
    return best


# The error of a map depends on the place, so a chart is better than one number.
def maps(r: Results) -> Figure:
    """Draw the area error of each map across the country."""
    # Four measured lines.
    m = r["maps"]
    # The first points are the far west and the far south.
    f = start("maps", 640, west=m["utm_22_by_longitude"][0][1], south=m["mercator_by_latitude"][0][1])
    # Longitudes under the first plot.
    across = [(i / 4, f"{t}°") for i, t in enumerate((-74, -64, -54, -44, -34))]
    # Percent beside the first plot.
    up = [(y / 18, f"{y}%") for y in (0, 6, 12, 18)]
    # From west to east.
    f.axes(70, 40, 650, 200, across, up, "longitude, at 12° south", "area error")
    # The zone is good only near its middle; Albers is good everywhere.
    for name, kind in (("utm_22_by_longitude", "app"), ("albers_by_longitude", "core")):
        # Both lines share one scale.
        f.line(70, 40, 650, 200, [(x, e) for x, e in m[name]], kind, (-74, -34), (0, 18))
    # Latitudes under the second plot.
    across = [(i / 4, f"{t:g}°") for i, t in enumerate((-33, -23.5, -14, -4.5, 5))]
    # Percent beside the second plot.
    up = [(y / 45, f"{y}%") for y in (0, 15, 30, 45)]
    # From south to north.
    f.axes(70, 360, 650, 200, across, up, "latitude, at 54° west", "area error")
    # Both errors grow away from the equator.
    for name, kind in (("mercator_by_latitude", "risk"), ("degrees_by_latitude", "external")):
        # Both lines share one scale.
        f.line(70, 360, 650, 200, [(x, e) for x, e in m[name]], kind, (-33, 5), (0, 45))
    # Names stand beside their lines.
    names = [(200, 100, "UTM zone 22", "app"), (360, 230, "Brazil Albers", "core")]
    # Two more for the second plot.
    names += [(210, 410, "Web Mercator", "risk"), (90, 525, "square degrees", "external")]
    # Each name has the colour of its line.
    for x, y, name, kind in names:
        # Bold, because thin coloured text is hard to read.
        f.text(x, y, name, 14, KINDS[kind], True)
    # The engine checks the layout when the file is written.
    return f


# Lateness is an error too, but only against a date.
def delay(r: Results) -> Figure:
    """Draw the hectares that are missing on each cut-off date."""
    # Every number here comes from the study.
    d = r["delay"]
    # The two waits go into the title.
    waits = {"dry": d["median_days_dry"], "wet": d["median_days_wet"], "gap": d["cloud_gap_ha"]}
    # The worst date goes into the key.
    f = start("delay", 390, date=d["worst_date"], **waits)
    # First days of every second month, counted from August.
    months = {"Aug": 0, "Oct": 61, "Dec": 122, "Feb": 184, "Apr": 243, "Jun": 304}
    # Positions as shares of the year.
    across = [(day / 364, name) for name, day in months.items()]
    # Round numbers beside the plot.
    up = [(y / 320, str(y)) for y in range(0, 321, 80)]
    # The plot area.
    f.axes(70, 40, 650, 290, across, up, "cut-off date of the report", "hectares missing")
    # The same satellites, with clouds and without.
    for name, kind in (("missing", "external"), ("missing_clear", "data")):
        # Both lines share one scale.
        f.line(70, 40, 650, 290, [(p["day"], p[name]) for p in d["curve"]], kind, (0, 364), (0, 320))
    # The large peak is not made by clouds.
    f.text(615, 64, "cuts after the last pass", 13.5, INK, True, "end")
    # The space between the lines.
    f.text(370, 210, "clouds hide this part", 13.5, KINDS["external"], True, "middle")
    # The engine checks the layout when the file is written.
    return f


# The mistake that no reader can see in the result.
def axes(r: Results) -> Figure:
    """Draw how swapped axes are found and corrected."""
    # The check with public data.
    p = r["prodes"]
    # Two areas and the number of polygons.
    f = start("axes", 400, official=p["official_ha"], swapped=p["swapped_ha"], count=p["polygons"])
    # The last message holds the measured numbers.
    values = {"measured": p["measured_ha"], "official": p["official_ha"]}
    # Texts without a mark stay as they are.
    messages = [(a, b, fill(text, **values), style) for a, b, text, style in TEXTS["messages"]]
    # The person and the reader of files.
    actors = [("a", "Analyst", "person"), ("r", "File reader", "source")]
    # The check stands between the file and the rules.
    actors += [("c", "Location check", "control"), ("m", "Measurement", "core")]
    # The engine places actors and messages.
    sequence(f, actors, messages)
    # The engine checks the layout when the file is written.
    return f


# The most important limit of the case, as a picture.
def life(r: Results) -> Figure:
    """Draw the states of an alert from the image to the verdict."""
    # Two zones, one over the other.
    f = start("life", 500)
    # The zone of the program.
    f.frame(20, 6, 720, 250, "Decided by the program", "external")
    # Every alert starts with an image.
    f.box("seen", 270, 44, 220, 66, "source", "Seen", "one image, one day", icon="cloud")
    # Too small to count.
    f.box("dropped", 60, 168, 230, 70, "external", "Dropped, but listed", "under the minimum size", icon="file")
    # Large enough to count.
    f.box("measured", 470, 168, 230, 70, "core", "Measured", "hectares, place, month", icon="shield")
    # The zone of people starts here.
    f.box("review", 470, 300, 230, 66, "person", "Under review", "visit or finer image", icon="person")
    # Evidence for a cut.
    f.box("confirmed", 470, 420, 230, 66, "gold", "Confirmed", "with evidence on file", icon="tick")
    # The size of the false alarm comes from the study.
    sand = fill("here: {ha:.1f} ha of river sand", ha=r["sandbank_ha"])
    # Evidence against a cut.
    f.box("closed", 60, 420, 230, 66, "risk", "Not a clearing", sand, icon="warning")
    # Small alerts leave the way.
    f.arrow("seen", "dropped", "too small", out="left", into="top")
    # The others are measured.
    f.arrow("seen", "measured", "large enough", out="right", into="top")
    # A person takes over.
    f.arrow("measured", "review", "ask")
    # The positive end.
    f.arrow("review", "confirmed", "evidence")
    # The other end is a normal result, not a failure.
    f.arrow("review", "closed", "no cut found", out="left", into="top")
    # The engine checks the layout when the file is written.
    return f


# What a caller sends and what comes back.
def model(r: Results) -> Figure:
    """Draw the records of the measurement."""
    # Three levels from input to table.
    f = start("model", 530)
    # The outline alone is not enough: the day decides the month.
    alert = [("id", "one alert"), ("seen", "day of the image"), ("shape", "outline")]
    # The first input.
    f.table("alert", 30, 6, 320, "source", "Alert", alert)
    # The second input needs only two fields.
    f.table("place", 410, 6, 320, "data", "Place", [("id", "official code"), ("shape", "borders")])
    # The fields of the report are explained in the text file.
    f.table("report", 180, 170, 400, "core", "Report", [(name, meaning) for name, meaning in TEXTS["report"]])
    # The line of the published table.
    row = [("month, place", "the key"), ("hectares", "seen here for the first time")]
    # Rows are the part that readers copy.
    f.table("row", 180, 420, 400, "gold", "Row", row)
    # Alerts give the ground.
    f.arrow("alert", "report", in_at=0.2)
    # Places give the borders.
    f.arrow("place", "report", in_at=0.8, via=146)
    # The table is inside the report.
    f.arrow("report", "row", "holds many")
    # The engine checks the layout when the file is written.
    return f


# Tables on the page and in the README come from the same function.
def tables(r: Results) -> list[tuple[str, list[str], list[list[str]]]]:
    """Return the results as tables of text."""
    # The choices and the reference of all differences.
    c, base = r["choices"], r["choices"]["reference_ha"]
    # Names and amounts of the choices that change the way of adding.
    amounts = [(name, c[key]) for name, key in TEXTS["tables"]["choices"]]
    # The strictest minimum size of the curve.
    amounts.append(("Minimum of 25 ha", r["minimum"][-1]["reported"]))
    # The maps are kept as differences, so the reference is added.
    for name, extra in c["projection_ha"].items():
        # The reference map has no error to show.
        if extra:
            # The name of the map is translated inside the sentence.
            amounts.append((fill("Measured on: {name}", name=words.say(name)), base + extra))
    # Name, amount and distance from the reference.
    mistakes = [[n, f"{v:,.1f} ha", f"{v - base:+,.1f} ha ({100 * (v / base - 1):+.1f}%)"] for n, v in amounts]
    # The two errors behind each total.
    trap = [[f"{p['minimum']:g}", f"{p['reported']:,.1f}", f"{p['missed']}", f"{p['false']}"] for p in r["minimum"]]
    # The texts of the first table hold marks for the numbers.
    study = [[fill(text, **r) for text in row] for row in TEXTS["tables"]["study"]]
    # The names of the columns say what is compared.
    against = ["Choice", "Reported", "Against the reference"]
    # Both errors get their own column, because the total hides them.
    hidden = ["Smallest alert", "Reported", "Missed", "Never cleared"]
    # Three tables, from the general to the detail.
    return [
        ("The study in numbers", ["Measure", "Result"], study),  # Read this one first.
        ("One wrong choice at a time", against, mistakes),  # The error budget.
        ("The minimum size (ha)", hidden, trap),  # The two hidden errors.
    ]


# Three facts that a reader should remember.
def cards(r: Results) -> list[tuple[str, str, str]]:
    """Return value, meaning and source of the headline numbers."""
    # The choices, the trap and the outside check.
    c, best, p = r["choices"], nearest(r), r["prodes"]
    # The distance between the lucky total and the truth.
    gap = abs(best["reported"] - r["truth_ha"])
    # The largest mistake in percent.
    more = f"+{100 * (c['added_ha'] / c['reference_ha'] - 1):.0f}%"
    # Hectares hidden behind the lucky total.
    wrong = f"{best['missed'] + best['false']:.0f} ha"
    # Where a reader finds each number again.
    source = "docs/results.json"
    # The meaning of the second card.
    trap = fill("wrong behind a total only {gap:.1f} ha from the truth", gap=gap)
    # The meaning of the third card.
    check = fill("ours; INPE publishes {ha:.2f} ha", ha=p["official_ha"])
    # Value, meaning and source of each card.
    return [
        (more, "when overlapping alerts are added and not joined", source),  # The largest mistake.
        (wrong, trap, source),  # The central trap.
        (f"{p['measured_ha']:.2f} ha", check, "data/prodes_clip.geojson"),  # The outside check.
    ]


# Everything is made in memory first, so a test can compare without writing.
def build() -> dict[Path, str]:
    """Return the text of every generated file."""
    # The measured results.
    r: Results = json.loads((ROOT / "docs" / "results.json").read_text(encoding="utf-8"))
    # The data of the simulator goes into the page as it is.
    raw = (SITE / "world.json").read_text(encoding="utf-8").strip()
    # The close-ups need the real shapes.
    world = make_world()
    # The same seed gives the same alerts as the study.
    alerts = watch_all(world)
    # Drawings that need only the results.
    drawings = [draw(r) for draw in (hero, context, budget, pipeline, minimum, maps, delay, axes, life, model)]
    # Drawings that need the shapes too.
    drawings += [forest(r, json.loads(raw)), double(world, alerts), slivers(r, world, alerts)]
    # svg() stops the build when a figure is hard to read.
    images = {drawing.name: drawing.svg() for drawing in drawings}
    # The rules of the case; the README leads to the other files.
    order = ("measure", "projection", "errors")
    # Each decision leads to its record.
    decisions = [(n, what, why, f"{REPO}/blob/main/docs/adr/{file}.md") for n, what, why, file in TEXTS["decisions"]]
    # The page of this repository.
    content = page.Page(
        title="Counting lost forest without counting it twice",  # The subject and the promise.
        lead=TEXTS["lead"],  # The answer comes first.
        repo=REPO,  # Leads to the code.
        hero="hero",  # The scene on top.
        numbers=cards(r),  # The three headline numbers.
        figures=list(TEXTS["captions"].items()),  # All other figures, in reading order.
        code=[f"src/deforestation/{name}.py" for name in order],  # The explained source files.
        results=tables(r),  # The measured numbers.
        limits=TEXTS["limits"],  # What the numbers do not say.
        decisions=decisions,  # What was chosen and what was refused.
        simulator_title="Try it: you publish the number",  # The task of the reader.
    )
    # The table of the simulator replaces its mark, so the page needs no second file.
    html = page.render(content, images).replace("{{WORLD}}", raw)
    # One file for each figure.
    files = {words.figures_folder() / f"{name}.svg": svg for name, svg in images.items()}
    # The page is the last file.
    return files | {words.page_file(): html}


# The task `docs` ends here.
def main() -> None:
    """Write figures and page in both languages, and list what has no translation."""
    # Both languages come from the same drawings.
    for code in words.LANGUAGES:
        # Everything inside the block uses this language.
        with words.language(code):
            # Build everything before the first write, so a fault changes nothing.
            files = build()
        # Each figure and the page.
        for path, text in files.items():
            # The folders of the second language may be new.
            path.parent.mkdir(parents=True, exist_ok=True)
            # The same bytes on every system.
            path.write_text(text, encoding="utf-8", newline="\n")
    # An empty dictionary means that both languages are complete.
    print(json.dumps(dict.fromkeys(words.missing, ""), indent=1, ensure_ascii=False))


# Only when the file is run, never on import.
if __name__ == "__main__":
    # Draw and write.
    main()
