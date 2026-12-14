"""Testy dla .agents/scripts/daily_note.py (wyłącznie unittest)."""

import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path

SKRYPT = Path(__file__).resolve().parents[1] / ".agents" / "scripts" / "daily_note.py"
_spec = importlib.util.spec_from_file_location("daily_note", SKRYPT)
daily_note = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(daily_note)

CHWILA = datetime(2026, 12, 14, 9, 5, 7)  # poniedziałek


class RenderujSzablonTest(unittest.TestCase):
    def renderuj(self, tekst):
        return daily_note.renderuj_szablon(tekst, CHWILA, "2026-12-14")

    def test_date_domyslny_format(self):
        self.assertEqual(self.renderuj("{{date}}"), "2026-12-14")

    def test_date_z_formatem(self):
        self.assertEqual(self.renderuj("{{date:YYYY-MM-DD}}"), "2026-12-14")
        self.assertEqual(self.renderuj("{{date:YYYY-MM}}"), "2026-12")
        self.assertEqual(self.renderuj("{{date:D.M.YY}}"), "14.12.26")

    def test_polskie_nazwy(self):
        self.assertEqual(self.renderuj("{{date:D MMMM YYYY (dddd)}}"), "14 grudnia 2026 (poniedziałek)")
        self.assertEqual(self.renderuj("{{date:ddd, MMM}}"), "pon, gru")

    def test_miesiac_w_mianowniku_bez_dnia(self):
        self.assertEqual(self.renderuj("{{date:MMMM YYYY}}"), "grudzień 2026")
        self.assertEqual(self.renderuj("{{date:DD [r.] MMMM}}"), "14 r. grudnia")

    def test_time(self):
        self.assertEqual(self.renderuj("{{time}}"), "09:05")
        self.assertEqual(self.renderuj("{{time:HH:mm:ss}}"), "09:05:07")

    def test_title(self):
        self.assertEqual(self.renderuj("# {{title}}"), "# 2026-12-14")

    def test_tekst_w_nawiasach_kwadratowych_jest_doslowny(self):
        self.assertEqual(self.renderuj("{{date:[Dzień] D}}"), "Dzień 14")

    def test_reszta_tekstu_bez_zmian(self):
        tekst = "- [ ] zadanie [[Zadania/Zadania|Lista]] {{nieznane}}"
        self.assertEqual(self.renderuj(tekst), tekst)


class GenerujNotatkeTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.sejf = Path(self._tmp.name) / "sejf"
        (self.sejf / "Baza Wiedzy" / "Szablony").mkdir(parents=True)
        self.szablon = self.sejf / "Baza Wiedzy" / "Szablony" / "Szablon Notatki Dziennej.md"

    def tearDown(self):
        self._tmp.cleanup()

    def uruchom(self):
        out = io.StringIO()
        with redirect_stdout(out):
            kod = daily_note.generuj_notatke(self.sejf, CHWILA)
        return kod, out.getvalue()

    def test_tworzy_notatke_z_szablonu_sejfu(self):
        self.szablon.write_text("# {{date:YYYY-MM-DD}}\n#daily #{{date:YYYY-MM}}\n", encoding="utf-8")
        kod, _ = self.uruchom()
        self.assertEqual(kod, 0)
        wynik = (self.sejf / "Daily Notes" / "2026-12-14.md").read_text(encoding="utf-8")
        self.assertEqual(wynik, "# 2026-12-14\n#daily #2026-12\n")

    def test_nie_nadpisuje_istniejacej(self):
        self.szablon.write_text("nowa", encoding="utf-8")
        (self.sejf / "Daily Notes").mkdir()
        cel = self.sejf / "Daily Notes" / "2026-12-14.md"
        cel.write_text("stara", encoding="utf-8")
        kod, out = self.uruchom()
        self.assertEqual(kod, 0)
        self.assertEqual(cel.read_text(encoding="utf-8"), "stara")
        self.assertIn("już istnieje", out)

    def test_brak_szablonu_czytelny_komunikat(self):
        kod, out = self.uruchom()
        self.assertEqual(kod, 1)
        self.assertIn("Szablon Notatki Dziennej.md", out)
        self.assertFalse((self.sejf / "Daily Notes" / "2026-12-14.md").exists())

    def test_folder_i_format_z_ustawien_obsidiana(self):
        self.szablon.write_text("{{title}}", encoding="utf-8")
        (self.sejf / ".obsidian").mkdir()
        (self.sejf / ".obsidian" / "daily-notes.json").write_text(
            '{"folder": "Dziennik/2026", "format": "DD.MM.YYYY"}', encoding="utf-8")
        kod, _ = self.uruchom()
        self.assertEqual(kod, 0)
        cel = self.sejf / "Dziennik" / "2026" / "14.12.2026.md"
        self.assertEqual(cel.read_text(encoding="utf-8"), "14.12.2026")

    def test_nie_wypisuje_liczby_zadan(self):
        self.szablon.write_text("x", encoding="utf-8")
        _, out = self.uruchom()
        self.assertNotIn("zadań", out)


class SzablonRepoTest(unittest.TestCase):
    def test_szablon_z_repo_renderuje_sie_bez_zmiennych(self):
        sejf = SKRYPT.parents[2] / "sejf"
        tekst = daily_note.sciezka_szablonu(sejf).read_text(encoding="utf-8")
        wynik = daily_note.renderuj_szablon(tekst, CHWILA, "2026-12-14")
        self.assertNotIn("{{", wynik)
        self.assertIn("2026-12-14", wynik)


if __name__ == "__main__":
    unittest.main()
