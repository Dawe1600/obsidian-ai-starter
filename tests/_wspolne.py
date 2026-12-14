"""Wspólne narzędzia testów: import skryptów z .agents/scripts/."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents" / "scripts"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def zaladuj_skrypt(nazwa: str):
    """Ładuje moduł z .agents/scripts/<nazwa>.py."""
    if nazwa in sys.modules:
        return sys.modules[nazwa]
    spec = importlib.util.spec_from_file_location(nazwa, SCRIPTS / f"{nazwa}.py")
    modul = importlib.util.module_from_spec(spec)
    sys.modules[nazwa] = modul
    spec.loader.exec_module(modul)
    return modul
