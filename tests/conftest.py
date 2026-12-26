"""Keep every test on this computer: no internet, no cloud account, no grid downloads.

What it does: removes cloud settings from the environment and refuses any connection to another host.
Who calls it: pytest, before it opens the first test file.
What it returns: the shared study result, computed once because it takes a few seconds.

    pytest -> conftest -> fake environment + guarded sockets -> tests
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# The environment is changed before any library reads it.
import os

# All connections of Python go through this module.
import socket

# Paths work the same on all systems.
from pathlib import Path

# Results are plain dictionaries.
from typing import Any

# pytest shares the study between test files.
import pytest

# A shell may hold real credentials; none of these names may reach a test.
for name in ("AWS_PROFILE", "AWS_DEFAULT_PROFILE", "AWS_SESSION_TOKEN", "DATABRICKS_HOST", "DATABRICKS_TOKEN"):
    # A missing name is fine.
    os.environ.pop(name, None)
# Words that no cloud accepts as a key.
os.environ.update(AWS_ACCESS_KEY_ID="testing", AWS_SECRET_ACCESS_KEY="testing", AWS_EC2_METADATA_DISABLED="true")
# Files that do not exist, so real profiles cannot be found.
os.environ.update(AWS_CONFIG_FILE="does-not-exist", AWS_SHARED_CREDENTIALS_FILE="does-not-exist")
# Port 9 on this computer always refuses.
os.environ["AWS_ENDPOINT_URL"] = "http://127.0.0.1:9"
# PROJ can download correction grids; that would make a result depend on the network.
os.environ["PROJ_NETWORK"] = "OFF"

# The repository is the folder above tests/.
ROOT = Path(__file__).resolve().parents[1]
# The original function is kept for local connections.
_connect = socket.socket.connect


# Replaces the normal connect for the whole test run.
def _local_only(self: socket.socket, address: Any) -> None:
    """Refuse every address that is not this computer."""
    # Unix sockets are plain text; network addresses start with the host.
    host = address[0] if isinstance(address, tuple) else "127.0.0.1"
    # The page test needs a local connection.
    if host not in ("127.0.0.1", "::1", "localhost"):
        # The message says which host was tried.
        raise RuntimeError(f"tests may not leave this computer: {host}")
    # Local addresses work as usual.
    _connect(self, address)


# mypy does not allow a new method on a class, but here it is the purpose.
socket.socket.connect = _local_only  # type: ignore[method-assign, assignment]  # The guard stays for the whole run.


# The study is slow, so all tests read one result.
@pytest.fixture(scope="session")
def fresh() -> tuple[dict[str, Any], dict[str, Any]]:
    """Run the whole study once and share it."""
    # Imported here, so that the environment above is ready first.
    from deforestation.experiments import study

    # The same call as `python tasks.py demo`.
    return study(ROOT / "data" / "prodes_clip.geojson")
