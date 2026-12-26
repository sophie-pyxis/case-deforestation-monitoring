"""Prove that the synthetic forest, the satellites and the study can be trusted.

What it does: checks the known truth, the outside check with public data, and the published numbers.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    make_world() -> areas add up?     study() -> same numbers as docs/results.json?
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# The committed results are JSON.
import json

# Finds the numbers inside an outline.
import re

# Paths work the same on all systems.
from pathlib import Path

# The shared study holds plain values.
from typing import Any

# Arrays of shapes are NumPy arrays.
import numpy as np

# pytest compares decimal numbers.
import pytest

# Geometry checks on the world itself.
import shapely

# The rulers under test.
from deforestation.projection import HECTARE, ellipsoid_hectares
from deforestation.satellite import watch_all  # What the satellites report.
from deforestation.world import RESERVE, make_world, to_degrees  # The forest with its truth.

# The repository is the folder above tests/.
ROOT = Path(__file__).resolve().parents[1]
# One world serves all tests, because nothing changes it.
WORLD = make_world()

# A shorter name for the pair that the study returns.
type Study = tuple[dict[str, Any], dict[str, Any]]


# If the truth were wrong, every error of the study would be wrong.
def test_the_truth_is_the_same_on_the_ellipsoid() -> None:
    """Flat metres and the ellipsoid agree on the cleared area."""
    # The cuts in degrees, as single polygons.
    parts = shapely.get_parts(to_degrees([cut.shape for cut in WORLD.clearings]))
    # The local map is an independent projection, so agreement means that both are right.
    assert ellipsoid_hectares(parts) == pytest.approx(WORLD.truth(365).area / HECTARE, rel=1e-5)


# Overlapping cuts would make the truth smaller than the sum of its parts.
def test_real_cuts_do_not_overlap_each_other_or_the_river() -> None:
    """Each hectare is cleared once, and water never."""
    # The sum of all cuts.
    total = sum(cut.shape.area for cut in WORLD.clearings)
    # Joined and added areas are equal only without overlap.
    assert WORLD.truth(365).area == pytest.approx(total)
    # Less than one square metre of water.
    assert WORLD.truth(365).intersection(WORLD.river).area < 1


# A gap between two municipalities would lose hectares without a message.
def test_municipalities_cover_the_forest_without_gap_or_overlap() -> None:
    """Three territories add up to the whole rectangle."""
    # Added areas count an overlap twice.
    added = sum(shape.area for shape in WORLD.municipalities.values())
    # Joined areas count it once.
    joined = shapely.union_all(list(WORLD.municipalities.values())).area
    # Both equal the rectangle of 24 by 18 km.
    assert added == pytest.approx(joined) == pytest.approx(24_000 * 18_000)


# The reserve follows the share that the law sets for forest in the Legal Amazon.
def test_each_reserve_is_eighty_percent_of_its_property() -> None:
    """The cut line of every reserve is in the right place."""
    # P09 is larger than its cell, because its claim reaches into the neighbour.
    for name in set(WORLD.reserves) - {"P09"}:
        # The share of this property.
        share = WORLD.reserves[name].area / WORLD.properties[name].area
        # Thirty halvings are far more precise than this limit.
        assert share == pytest.approx(RESERVE, abs=1e-6)


# A study that changes between runs cannot be repeated by a reader.
def test_the_same_seed_gives_the_same_alerts() -> None:
    """Two runs give the same alerts, point by point."""
    # Both runs start from their own world.
    first, second = watch_all(WORLD), watch_all(make_world())
    # Same ids in the same order.
    assert [alert.id for alert in first] == [alert.id for alert in second]
    # Same outlines, point by point, without any tolerance.
    assert shapely.equals_exact(np.array([a.shape for a in first]), np.array([a.shape for a in second])).all()


# An alert before the cut would make the study too optimistic.
def test_no_satellite_sees_a_cut_before_it_happens() -> None:
    """Every alert lies on ground that was open on its day."""
    # Sand is the only open ground that is not a cut.
    sand = shapely.union_all(list(WORLD.sandbanks))
    # Every tenth alert is enough to find a mistake in the order of time.
    for alert in watch_all(WORLD)[::10]:
        # Position errors and lost details stay well under 150 metres.
        open_ground = WORLD.truth(alert.day).union(sand).buffer(150)
        # The alert must be inside.
        assert open_ground.covers(alert.shape)


# The only check that does not depend on our own inventions.
def test_our_area_equals_the_area_that_inpe_publishes(fresh: Study) -> None:
    """The public polygons have the official size on our map."""
    # The part of the study with public data.
    prodes = fresh[0]["prodes"]
    # The official areas are rounded to 0.01 ha in the source.
    assert prodes["measured_ha"] == pytest.approx(prodes["official_ha"], rel=1e-4)
    # The wrong axis order gives a number that looks normal and is 42% too small.
    assert prodes["swapped_ha"] < 0.6 * prodes["official_ha"]


# The clip may hold only what the study needs.
def test_the_public_clip_has_no_owner_or_property_fields() -> None:
    """Each feature has an id, a day and an area, and nothing else."""
    # Read as plain JSON, without our reader.
    features = json.loads((ROOT / "data" / "prodes_clip.geojson").read_text(encoding="utf-8"))["features"]
    # A new field must be a decision, not an accident.
    assert {key for feature in features for key in feature["properties"]} == {"id", "seen", "area_km"}


# The lesson of the case must stay true when the code changes.
def test_a_total_can_be_right_while_its_parts_are_wrong(fresh: Study) -> None:
    """At one minimum size the errors cancel each other, here and in ten other forests."""
    # The same question in forests with other seeds.
    others = fresh[0]["other_forests"]
    # In each of them one total is within one percent of the truth.
    assert others["largest_gap_percent"] < 1
    # And hides more than ten percent of wrong ground.
    assert others["wrong_range_percent"][0] > 10
    # The truth that nobody has with real data.
    truth = fresh[0]["truth_ha"]
    # The total that is nearest to the truth.
    best = min(fresh[0]["minimum"], key=lambda point: abs(point["reported"] - truth))
    # The total is right within one percent.
    assert best["reported"] == pytest.approx(truth, rel=0.01)
    # More than ten percent of the ground is wrong.
    assert best["missed"] + best["false"] > 0.1 * truth


# Processors may differ in a last digit; anything larger is a real change of the result.
SMALL = {"results.json": 0.11, "site/world.json": 1.01}


# Tables, texts and drawings are compared in different ways, so this walks through all of them.
def same(new: Any, kept: Any, bound: float) -> bool:
    """Say whether two results agree: names, counts and texts exactly, measured numbers within a bound."""
    # The same names in the same order.
    if isinstance(new, dict):
        # A missing or new name is a change of structure.
        return list(new) == list(kept) and all(same(new[name], kept[name], bound) for name in new)
    # Lists and tuples are the same thing in JSON.
    if isinstance(new, list | tuple):
        # Every position must agree.
        return len(new) == len(kept) and all(same(a, b, bound) for a, b in zip(new, kept, strict=True))
    # Outlines are texts with numbers; their letters say how many points there are.
    if isinstance(new, str) and isinstance(kept, str) and new.startswith("M") and "L" in new:
        # The whole units of both outlines.
        a, b = ([int(unit) for unit in re.findall(r"-?\d+", text)] for text in (new, kept))
        # The same number of points, each within the bound.
        return len(a) == len(b) and max(abs(x - y) for x, y in zip(a, b, strict=True)) <= bound
    # Only decimal numbers are measured; whole hectares of the page are rounded and use the larger bound.
    if isinstance(new, float) or (isinstance(new, int) and bound > 1):
        # The bound is stated in the README.
        return bool(abs(new - kept) <= bound)
    # Counts, dates and names have no tolerance.
    return bool(new == kept)


# The page and the README show the committed files, so they must be the real result.
def test_the_committed_results_are_what_the_study_gives(fresh: Study) -> None:
    """Running the study again gives the files in docs/."""
    # One result for each file.
    for value, name in zip(fresh, ("results.json", "site/world.json"), strict=True):
        # The committed file.
        kept = json.loads((ROOT / "docs" / name).read_text(encoding="utf-8"))
        # The bound belongs to the file: tenths of a hectare in the results, whole units on the page.
        assert same(value, kept, SMALL[name]), f"{name} is old: run python tasks.py demo"


# The bound must not hide a real change.
def test_the_comparison_sees_a_change_above_the_last_digit() -> None:
    """A tenth passes; half a hectare, a new count and a moved point do not."""
    # The last digit may differ between processors.
    assert same({"ha": 1692.3, "n": 133}, {"ha": 1692.2, "n": 133}, 0.11)
    # Half a hectare is a different result.
    assert not same({"ha": 1692.3}, {"ha": 1692.8}, 0.11)
    # A count is exact.
    assert not same({"n": 133}, {"n": 134}, 0.11)
    # An outline with another point is another outline.
    assert not same("M1 2L3 4Z", "M1 2L3 4L5 6Z", 1.01)


# The simulator and the study are two calculations of the same report.
def test_the_simulator_table_agrees_with_the_measurement(fresh: Study) -> None:
    """The last day of the table is close to the report of the year."""
    # The results and the page data.
    results, page = fresh
    # The position of the reference size.
    size = page["minimums"].index(3.0)
    # Equal area, joined, reference size, last cut-off date.
    total = sum(page["table"][0][0][size][-1])
    # Three rounded municipalities may differ by two hectares.
    assert total == pytest.approx(results["choices"]["reference_ha"], abs=2)
    # The same for the sum of all alerts.
    assert sum(page["table"][0][1][size][-1]) == pytest.approx(results["choices"]["added_ha"], abs=5)
