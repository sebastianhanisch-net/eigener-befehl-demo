"""Gemeinsame Fixtures."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import ebf_evaluation as E  # noqa: E402


@pytest.fixture(scope="session")
def daten():
    return E.lade_daten()
