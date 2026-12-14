#!/usr/bin/env python3
"""
sync_skills.py - Lustrzana kopia skilli z .agents/skills/ do .claude/skills/.

Claude Code wykrywa skille wyłącznie w .claude/skills/, a pozostałe narzędzia
(Antigravity, Cursor, OpenCode) czytają je z .agents/skills/. Źródłem prawdy jest
zawsze .agents/skills/. Kopia zamiast dowiązania symbolicznego, bo symlinki
w Gicie psują się na Windowsie.

Domyślnie nadpisuje i dodaje pliki, a skille istniejące tylko w .claude/skills/
jedynie zgłasza. Z flagą --prune usuwa je.
Zero zewnętrznych zależności.
"""

from __future__ import annotations

import argparse
import filecmp
from pathlib import Path
import shutil
import sys

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Kopiuje .agents/skills/ do .claude/skills/.")
    parser.add_argument("--prune", action="store_true", help="Usuń skille, których nie ma w .agents/skills/.")
    args = parser.parse_args(argv)

    root = Path(__file__).resolve().parents[2]
    src = root / ".agents" / "skills"
    dst = root / ".claude" / "skills"
    if not src.is_dir():
        print(f"❌ Brak katalogu źródłowego: {src}")
        return 1
    if dst.is_symlink():
        print(f"❌ {dst} jest dowiązaniem symbolicznym: usuń je ręcznie i uruchom ponownie.")
        return 1
    dst.mkdir(parents=True, exist_ok=True)

    zmienione = 0
    for plik in sorted(p for p in src.rglob("*") if p.is_file()):
        cel = dst / plik.relative_to(src)
        if cel.is_file() and filecmp.cmp(plik, cel, shallow=False):
            continue
        cel.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(plik, cel)
        zmienione += 1
        print(f"  ✏️  {cel.relative_to(root).as_posix()}")

    zrodlowe = {p.name for p in src.iterdir() if p.is_dir()}
    nadmiarowe = sorted(p for p in dst.iterdir() if p.is_dir() and p.name not in zrodlowe)
    for katalog in nadmiarowe:
        if args.prune:
            shutil.rmtree(katalog)
            print(f"  🗑️  usunięto {katalog.relative_to(root).as_posix()}")
        else:
            print(f"  ⚠️  {katalog.relative_to(root).as_posix()} nie istnieje w .agents/skills/ (usuń flagą --prune)")

    print(f"✨ Zsynchronizowano skille: {zmienione} plików zaktualizowano.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
