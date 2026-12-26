"""Name every reason for which a measurement must stop.

What it does: gives one class per cause, so that a caller can react to the cause and not to words.
Who calls it: projection.py, measure.py and geojson.py raise them; __main__.py prints them.
What it returns: nothing; these are exceptions.

    bad input -> named error -> the run stops -> no wrong number is published
"""


# One parent lets the command line catch our errors and still show real bugs in full.
class MeasurementError(ValueError):
    """The number would be wrong, so there is no number."""


# Without a reference system, coordinates are only numbers.
class UnknownCrsError(MeasurementError):
    """The layer does not say which coordinate system it uses."""


# Catches swapped latitude and longitude, and shapes that cross the 180 degree meridian.
class OutsideAreaError(MeasurementError):
    """A shape lies where the equal-area projection was not made to work."""


# An alert with no surface would otherwise vanish from the sum without a message.
class BadShapeError(MeasurementError):
    """A shape is missing, or has no surface to measure."""


# Two rows with one id would be added together or would break the ranking.
class BadIdError(MeasurementError):
    """An id is used more than once."""


# An alert without a day belongs to no month, so it must not reach the table.
class BadDateError(MeasurementError):
    """The day of an alert is missing or cannot be read."""


# The last guard: the parts must add up to the whole.
class ReconciliationError(MeasurementError):
    """Area was lost or invented between the input and the result."""
