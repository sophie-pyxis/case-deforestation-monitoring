"""Give the command line three tasks: open the page, repeat the study, or measure your own files.

What it does: reads the words after `python -m deforestation` and calls the right function.
Who calls it: tasks.py, and a reader at a terminal.
What it returns: the exit code; 0 is success and 1 is a measurement that was refused.

    up      -> short report -> http://127.0.0.1:8150
    study   -> experiments  -> docs/results.json + docs/site/world.json
    measure -> two GeoJSON files -> ranking
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# argparse writes the help text from the list of options.
import argparse

# functools.partial gives the web handler its folder.
import functools

# The page is a set of files, so the server of the standard library is enough.
import http.server

# Results are kept as JSON, because Python, the page and a person can all read it.
import json

# The rules for a used port are not the same on every system.
import os

# The exit code goes back to the shell.
import sys

# Paths work the same on all systems.
from pathlib import Path

# Every refusal of the rules has this parent.
from .errors import MeasurementError

# The study is one function.
from .experiments import study
from .geojson import read_alerts, read_places  # The readers for the files of a user.
from .measure import measure, ranking  # The rules themselves.

# These ports belong to this repository, so several case studies can run together.
PORTS = range(8150, 8160)


# A log line for each picture would hide the address that the reader needs.
class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Serve files without a log line for each one."""

    # The name of this method is fixed by the standard library.
    def log_message(self, format: str, *args: object) -> None:
        """Write nothing."""


# Windows gives this option another meaning, so the default of the standard library is not safe there.
class LocalServer(http.server.ThreadingHTTPServer):
    """A server that never shares its port with another program."""

    # On Linux and macOS this only allows a quick restart; on Windows two servers could take one port.
    allow_reuse_address = os.name != "nt"
    # Two servers on one port would answer in turns.
    allow_reuse_port = False


# The first free port is used, so an old window does not block a new one.
def make_server(folder: Path, ports: range = PORTS) -> LocalServer:
    """Return a local server for the page."""
    # The handler needs to know its folder.
    handler = functools.partial(_QuietHandler, directory=str(folder))
    # Try the ports in order.
    for port in ports:
        # A used port raises an error, which is normal here.
        try:
            # Only this computer can open the page.
            return LocalServer(("127.0.0.1", port), handler)
        # Another program has this port.
        except OSError:
            # Try the next one.
            continue
    # All ports are used, which needs a person.
    raise OSError(f"no free port between {ports.start} and {ports.stop - 1}")


# Prints the answer before the page opens, for readers who stay in the terminal.
def _summary(results: dict[str, object]) -> str:
    """Return the main numbers of the study as text."""
    # The choices hold the reference and its variations.
    choices = results["choices"]
    # mypy needs to know that this is a dictionary.
    assert isinstance(choices, dict)
    # The map error is kept as a difference, so the reference is added.
    web = choices["reference_ha"] + choices["projection_ha"]["Web Mercator"]
    # Four lines are enough to see the point of the case.
    return "\n".join(
        [  # The spaces keep the numbers in one column.
            # The number that nobody has in real life.
            f"really cleared                 {results['truth_ha']:>8} ha",
            # The number that the rules give.
            f"reported by the rules here     {choices['reference_ha']:>8} ha",
            # The most common mistake.
            f"every alert added              {choices['added_ha']:>8} ha",
            # The quiet mistake.
            f"measured on a web map          {web:>8.1f} ha",
        ]
    )


# The entry point for tasks.py and for the installed command.
def main(arguments: list[str] | None = None) -> int:
    """Run one task and return its exit code."""
    # The description appears in the help text.
    parser = argparse.ArgumentParser(prog="deforestation", description="Measure cleared area without counting twice.")
    # The folder of the repository is the usual place to run from.
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="folder that holds docs/ and data/")
    # One word chooses the task.
    tasks = parser.add_subparsers(dest="task", required=True)
    # Shows the results and serves the page.
    tasks.add_parser("up", help="print the main numbers and serve the page on this computer")
    # Repeats all measurements.
    tasks.add_parser("study", help="run every experiment again and write the results")
    # For data of the reader.
    files = tasks.add_parser("measure", help="measure your own GeoJSON files")
    # Two files are needed.
    files.add_argument("alerts", type=Path, help="features with the properties id and seen (YYYY-MM-DD)")
    # The second file gives the borders.
    files.add_argument("places", type=Path, help="features with the property id")
    # Zero keeps every alert.
    files.add_argument("--min-ha", type=float, default=0.0, help="ignore alerts smaller than this")
    # Wrong words end here with a help text.
    options = parser.parse_args(arguments)
    # The results live beside the page.
    docs = options.root / "docs"
    # The study writes the files that everything else reads.
    if options.task == "study":
        # About ten seconds of work.
        results, page = study(options.root / "data" / "prodes_clip.geojson")
        # Indented, so that a change is easy to see in Git.
        (docs / "results.json").write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8", newline="\n")
        # Compact, because it goes into the page.
        (docs / "site" / "world.json").write_text(
            # No spaces between the values.
            json.dumps(page, separators=(",", ":")) + "\n",
            encoding="utf-8",  # The same bytes on every system.
            newline="\n",  # Windows would write other line ends.
        )
        # The reader sees the answer at once.
        print(_summary(results))
        # The task is complete.
        return 0
    # The page is served until the reader presses Ctrl+C.
    if options.task == "up":
        # The numbers come from the last study.
        print(_summary(json.loads((docs / "results.json").read_text(encoding="utf-8"))))
        # The server is closed even when the reader stops it.
        with make_server(docs) as server:
            # flush shows the address at once, also when the output goes to a file.
            print(f"\nopen http://127.0.0.1:{server.server_address[1]}/  (Ctrl+C to stop)", flush=True)
            # Runs for ever.
            server.serve_forever()
        # Reached only when another thread stops the server.
        return 0
    # A refusal is an answer, so it is shown without a stack trace.
    try:
        # Each file names its own coordinate system.
        (alerts, crs), (places, other) = read_alerts(options.alerts), read_places(options.places)
        # Two systems in one call would put the layers in different positions.
        if crs != other:
            # This program does not choose for the user.
            raise MeasurementError(f"the files use different coordinate systems: {crs} and {other}")
        # The rules of this project.
        report = measure(alerts, places, crs, options.min_ha)
    # The sentence of the error is written for the owner of the data.
    except MeasurementError as error:
        # The error channel keeps the output clean for other programs.
        print(f"refused: {error}", file=sys.stderr)
        # One tells the shell that there is no number.
        return 1
    # The amounts that explain the table come first.
    print(f"total {report.total:.2f} ha | outside {report.outside:.2f} | shared {report.shared:.2f}")
    # Alerts that were left out or repaired are never hidden.
    print(f"dropped {report.dropped:.2f} ha in {report.dropped_alerts} alerts | repaired {len(report.repaired)}")
    # One line for each place, the highest share first.
    for name, hectares, share in ranking(report, places, crs):
        # Aligned columns are easier to compare.
        print(f"{name:<20}{hectares:>12.2f} ha{share:>9.3f} %")
    # The task is complete.
    return 0


# Runs only as a program, never on import.
if __name__ == "__main__":
    # Ctrl+C is the normal way to stop the page.
    try:
        # The exit code goes back to the shell.
        sys.exit(main())
    # The reader stopped the server.
    except KeyboardInterrupt:
        # Leave without a stack trace.
        sys.exit(0)
