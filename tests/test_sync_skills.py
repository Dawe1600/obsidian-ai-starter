"""Testy sync_skills.py, w tym trybu --check."""

from __future__ import annotations

import contextlib
import io
from pathlib import Path
import tempfile
import unittest

from tests._wspolne import zaladuj_skrypt

sync_skills = zaladuj_skrypt("sync_skills")


class TestSyncSkills(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.src = self.root / ".agents" / "skills"
        self.dst = self.root / ".claude" / "skills"
        (self.src / "alfa").mkdir(parents=True)
        (self.src / "alfa" / "SKILL.md").write_text("alfa\n", encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def uruchom(self, *argv: str) -> tuple[int, str]:
        bufor = io.StringIO()
        with contextlib.redirect_stdout(bufor):
            kod = sync_skills.main(["--root", str(self.root), *argv])
        return kod, bufor.getvalue()

    def test_synchronizacja_kopiuje(self) -> None:
        self.assertEqual(self.uruchom()[0], 0)
        self.assertEqual((self.dst / "alfa" / "SKILL.md").read_text(encoding="utf-8"), "alfa\n")

    def test_check_zgodne_zwraca_0(self) -> None:
        self.uruchom()
        self.assertEqual(self.uruchom("--check")[0], 0)

    def test_check_brakujacy_plik_zwraca_1_i_nie_kopiuje(self) -> None:
        kod, wyjscie = self.uruchom("--check")
        self.assertEqual(kod, 1)
        self.assertIn("alfa/SKILL.md", wyjscie)
        self.assertFalse((self.dst / "alfa" / "SKILL.md").exists())

    def test_check_rozna_tresc_zwraca_1(self) -> None:
        self.uruchom()
        (self.dst / "alfa" / "SKILL.md").write_text("zmienione\n", encoding="utf-8")
        self.assertEqual(self.uruchom("--check")[0], 1)
        self.assertEqual((self.dst / "alfa" / "SKILL.md").read_text(encoding="utf-8"), "zmienione\n")

    def test_check_nadmiarowy_skill_zwraca_1(self) -> None:
        self.uruchom()
        (self.dst / "beta").mkdir()
        (self.dst / "beta" / "SKILL.md").write_text("beta\n", encoding="utf-8")
        kod, wyjscie = self.uruchom("--check")
        self.assertEqual(kod, 1)
        self.assertIn("beta", wyjscie)
        self.assertTrue((self.dst / "beta").exists())

    def test_check_nadmiarowy_plik_w_skillu_zwraca_1(self) -> None:
        self.uruchom()
        (self.dst / "alfa" / "stary.md").write_text("x\n", encoding="utf-8")
        self.assertEqual(self.uruchom("--check")[0], 1)

    def test_check_i_prune_wykluczaja_sie(self) -> None:
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            self.uruchom("--check", "--prune")


if __name__ == "__main__":
    unittest.main()
