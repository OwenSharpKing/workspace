import os
import sys
import tempfile
from pathlib import Path

import pytest

# Isolate every test run in a fresh SQLite file before importing the app.
_TMP = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_TMP.close()
os.environ["ORDER_DASHBOARD_DB"] = _TMP.name

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session", autouse=True)
def _cleanup():
    yield
    try:
        os.unlink(_TMP.name)
    except OSError:
        pass
