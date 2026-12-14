"""Preset setupu dla forków zespołowych (issue #7).

Jeśli istnieje .agents/setup-preset.md, skill setup bierze z niego strukturę
folderów i opis organizacji, a pyta tylko o rolę, ton i narzędzia.
"""

import re
import unittest
from pathlib import Path

from test_jedno_zrodlo_regul import FRAZY_REGUL

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ROOT / ".agents"
PRZYKLAD = AGENTS / "setup-preset.example.md"
SETUP = AGENTS / "skills" / "setup" / "SKILL.md"

SEKCJE = ["## Opis organizacji", "## Struktura folderów", "## Domyślne ustalenia"]


def sekcja(tresc: str, naglowek: str) -> str:
    return tresc.split(naglowek, 1)[1].split("\n## ", 1)[0]


class PrzykladowyPreset(unittest.TestCase):
    def setUp(self):
        self.tresc = PRZYKLAD.read_text(encoding="utf-8")

    def test_ma_sekcje_formatu(self):
        for sekcja in SEKCJE:
            with self.subTest(sekcja=sekcja):
                self.assertIn(sekcja, self.tresc)

    def test_struktura_zawiera_foldery_wymagane_przez_setup(self):
        struktura = sekcja(self.tresc, "## Struktura folderów")
        for folder in ["Daily Notes/", "Zadania/", "Baza Wiedzy/", "_zasoby/"]:
            with self.subTest(folder=folder):
                self.assertIn(f"`{folder}`", struktura)

    def test_bez_kopii_regul_pracy(self):
        tresc = self.tresc.lower()
        for regula, frazy in FRAZY_REGUL.items():
            for fraza in frazy:
                with self.subTest(fraza=fraza):
                    self.assertNotIn(fraza, tresc, regula)

    def test_bez_pauz(self):
        self.assertIsNone(re.search("[\u2013\u2014]", self.tresc))


class SetupObslugujePreset(unittest.TestCase):
    def setUp(self):
        self.tresc = SETUP.read_text(encoding="utf-8")

    def test_wykrywa_plik_presetu(self):
        self.assertIn("`.agents/setup-preset.md`", self.tresc)
        self.assertIn("`.agents/setup-preset.example.md`", self.tresc)

    def test_z_presetem_pomija_wybor_struktury(self):
        tryb = sekcja(self.tresc, "Tryb presetu")
        self.assertIn("Pomiń Krok 2.1", tryb)
        for temat in ["rolę użytkownika", "ton i charakter asystenta", "narzędzia"]:
            with self.subTest(temat=temat):
                self.assertIn(temat, tryb)

    def test_odwoluje_sie_do_sekcji_przykladu(self):
        for naglowek in SEKCJE:
            with self.subTest(naglowek=naglowek):
                self.assertIn(f"*{naglowek[3:]}*", self.tresc)

    def test_szablon_nie_ma_aktywnego_presetu(self):
        self.assertFalse((AGENTS / "setup-preset.md").exists())


if __name__ == "__main__":
    unittest.main()
