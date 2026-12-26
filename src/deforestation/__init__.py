"""Deforested area per place and month, with no hectare counted twice and none lost in silence.

What it does: marks this folder as a package and names its public functions in one place.
Who calls it: anyone who writes `import deforestation`.
What it returns: the functions and types listed in __all__.

    geojson / world -> measure() -> Report -> ranking()
"""

# Only the finished functions are offered; helpers stay in their own files.
from .measure import Alert, Place, Report, measure, ranking

# A short public list tells readers what is safe to depend on.
__all__ = ["Alert", "Place", "Report", "measure", "ranking"]
