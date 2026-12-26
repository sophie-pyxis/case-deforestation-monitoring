"""Prove the command line, the file reader, the local server and the isolation from the internet.

What it does: writes small files, runs the program on them, and opens the page on this computer.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion stops the CI.

    small files -> main(["measure", ...]) -> text or refusal     make_server() -> 127.0.0.1 only
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# Test files are written as JSON.
import json

# The environment must hold no real credentials.
import os

# The guard of conftest.py works on this module.
import socket

# The server runs beside the test.
import threading

# The standard library is enough to open a local page.
import urllib.request

# Paths work the same on all systems.
from pathlib import Path

# File contents may hold any value.
from typing import Any

# pytest catches output and expected errors.
import pytest

# The entry point and the server under test.
from deforestation.__main__ import main, make_server

# One good alert, used by most tests.
ALERT = [{"id": "a", "seen": "2025-08-02"}]


# One helper keeps the test files short.
def write(path: Path, properties: list[dict[str, Any]], crs: str = "") -> str:
    """Write squares of a tenth of a degree, side by side, as GeoJSON."""
    # One square for each set of properties.
    features = []
    # Squares stand next to each other from west to east.
    for index, facts in enumerate(properties):
        # Left and right side of this square.
        a, b = -44.6 + index * 0.1, -44.5 + index * 0.1
        # A closed ring, as the standard asks.
        ring = [[a, -19.6], [b, -19.6], [b, -19.5], [a, -19.5], [a, -19.6]]
        # The geometry part of the feature.
        geometry = {"type": "Polygon", "coordinates": [ring]}
        # One feature in the form of the standard.
        features.append({"type": "Feature", "properties": facts, "geometry": geometry})
    # The collection holds all squares.
    content: dict[str, Any] = {"type": "FeatureCollection", "features": features}
    # Older files name their system.
    if crs:
        # The form that was used before the standard of 2016.
        content["crs"] = {"type": "name", "properties": {"name": crs}}
    # The encoding is fixed by the standard.
    path.write_text(json.dumps(content), encoding="utf-8")
    # The command line takes text.
    return str(path)


# The normal way for a reader with own data.
def test_your_own_files_are_measured(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Two files give a ranking and the amounts behind it."""
    # One alert that covers the first place.
    alerts = write(tmp_path / "alerts.geojson", ALERT)
    # Two places side by side.
    places = write(tmp_path / "places.geojson", [{"id": "3100104"}, {"id": "3100203"}])
    # Zero means success.
    assert main(["measure", alerts, places]) == 0
    # What the reader sees.
    output = capsys.readouterr().out
    # The official code comes back unchanged, and its territory is fully reported.
    assert "3100104" in output and "100.000 %" in output


# In version 1 an alert without a month left the total with no message.
def test_an_alert_without_a_day_is_refused_by_name(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A missing day stops the run and names the alert."""
    # The second alert has no day.
    alerts = write(tmp_path / "alerts.geojson", [*ALERT, {"id": "late", "seen": None}])
    # Any place is good enough here.
    places = write(tmp_path / "places.geojson", [{"id": "p"}])
    # One means that there is no number.
    assert main(["measure", alerts, places]) == 1
    # The message goes to the error channel and names the alert.
    assert "'late' has no valid day" in capsys.readouterr().err


# Two systems in one run put the layers in different places.
def test_files_with_different_systems_are_refused(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """The program does not choose a system for the reader."""
    # An alert without an entry is WGS 84 by the standard.
    alerts = write(tmp_path / "alerts.geojson", ALERT)
    # A place from an old map.
    places = write(tmp_path / "places.geojson", [{"id": "p"}], "EPSG:4618")
    # There is no number.
    assert main(["measure", alerts, places]) == 1
    # Both systems are named.
    assert "EPSG:4326 and EPSG:4618" in capsys.readouterr().err


# A misspelt code must give advice and not a stack trace.
def test_an_unknown_system_is_refused(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A code that does not exist stops the run."""
    # The systems are equal, so the check of the code decides.
    alerts = write(tmp_path / "alerts.geojson", ALERT, "EPSG:999999")
    # The same wrong code in the second file.
    places = write(tmp_path / "places.geojson", [{"id": "p"}], "EPSG:999999")
    # There is no number.
    assert main(["measure", alerts, places]) == 1
    # The message shows the code.
    assert "unknown coordinate system: 'EPSG:999999'" in capsys.readouterr().err


# The page must open without a cloud and without other computers.
def test_the_page_is_served_only_on_this_computer(tmp_path: Path) -> None:
    """The server answers on 127.0.0.1 and takes the next port when one is in use."""
    # A page with one word.
    (tmp_path / "index.html").write_text("forest", encoding="utf-8")
    # Two servers at once, as with two open windows.
    with make_server(tmp_path) as first, make_server(tmp_path) as second:
        # Each has its own port.
        assert first.server_address[1] != second.server_address[1]
        # No other computer can connect.
        assert {first.server_address[0], second.server_address[0]} == {"127.0.0.1"}
        # The server needs its own thread while the test asks.
        threading.Thread(target=second.serve_forever, daemon=True).start()
        # Ask like a browser.
        with urllib.request.urlopen(f"http://127.0.0.1:{second.server_address[1]}/", timeout=5) as answer:
            # The page arrives unchanged.
            assert answer.read() == b"forest"
        # Stop the thread before the socket closes.
        second.shutdown()


# A real credential in the shell must never reach this project.
def test_the_suite_cannot_leave_this_computer() -> None:
    """Connections to other hosts are refused, and cloud settings are fake."""
    # The address is reserved for documentation and belongs to nobody.
    with socket.socket() as line, pytest.raises(RuntimeError, match="may not leave"):
        # The guard answers before anything is sent.
        line.connect(("192.0.2.1", 443))
    # The names that select a real account are gone.
    assert not {"AWS_PROFILE", "AWS_SESSION_TOKEN", "DATABRICKS_TOKEN"} & set(os.environ)
    # The key is a word and not a key.
    assert os.environ["AWS_ACCESS_KEY_ID"] == "testing"


# The strongest isolation is to have nothing that could connect.
def test_the_package_uses_no_network_and_no_cloud_library() -> None:
    """No source file of the package imports a client."""
    # Only the package counts; the fetch tool is a separate program.
    folder = Path(__file__).resolve().parents[1] / "src"
    # All code as one text.
    code = "\n".join(path.read_text(encoding="utf-8") for path in folder.rglob("*.py"))
    # Libraries that open connections to other computers.
    for name in ("boto3", "azure", "databricks", "requests", "httpx", "urllib"):
        # Neither form of an import may appear.
        assert f"import {name}" not in code and f"from {name}" not in code
