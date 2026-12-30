import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

from build import build  # noqa: E402


@pytest.fixture(scope="session")
def db():
    """All tables, built once from the real data."""
    return build()


@pytest.fixture(scope="session")
def summary():
    return json.loads((ROOT / "results" / "summary.json").read_text(encoding="utf-8"))
