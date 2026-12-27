"""Testy vault_lint.py na mini-sejfie z tests/fixtures/mini_sejf."""

from __future__ import annotations

import contextlib
from datetime import date
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from tests._wspolne import FIXTURES, zaladuj_skrypt

vault_lint = zaladuj_skrypt("vault_lint")


class MiniSejf(unittest.TestCase):
    """Każdy test pracuje na świeżej kopii mini-sejfu w katalogu tymczasowym."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "repo"
        shutil.copytree(FIXTURES / "mini_sejf", self.root)
        self.sejf = self.root / "sejf"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def uruchom_main(self, *argv: str) -> tuple[int, str]:
        bufor = io.StringIO()
        with contextlib.redirect_stdout(bufor), contextlib.redirect_stderr(bufor):
            kod = vault_lint.main(["--path", str(self.sejf), *argv])
        return kod, bufor.getvalue()

    def uwagi(self, *argv: str) -> list[dict]:
        return json.loads(self.uruchom_main("--json", *argv)[1])["issues"]

    def audyt(self, *argv: str) -> set[tuple[str, str, str]]:
        return {(u["rule"], u["file"], u["detail"]) for u in self.uwagi(*argv)}

    def reguly(self, *argv: str) -> set[tuple[str, str]]:
        return {(r, f) for r, f, _ in self.audyt(*argv)}


class TestRegul(MiniSejf):
    def test_martwy_link(self) -> None:
        self.assertIn(("dead_link", "Notatki/Martwy.md", "[[Nie Istnieje]]"), self.audyt())

    def test_link_do_zalacznika_nie_jest_martwy(self) -> None:
        martwe = {d for r, f, d in self.audyt() if r == "dead_link"}
        self.assertEqual(martwe, {"[[Nie Istnieje]]"})

    def test_regula_pulpitu(self) -> None:
        self.assertIn(("pulpit_backlink", "Notatki/Martwy.md", "[[Pulpit]]"), self.audyt())
        pulpit = {f for r, f in self.reguly() if r == "pulpit_backlink"}
        self.assertEqual(pulpit, {"Notatki/Martwy.md"})

    def test_mermaid_niecytowany_nawias(self) -> None:
        mermaid = {(f, d) for r, f, d in self.audyt() if r == "mermaid_label"}
        self.assertEqual(mermaid, {("Notatki/Diagram.md", "|krok (1)|")})

    def test_brak_tagu_w_bazie_wiedzy(self) -> None:
        tagi = {f for r, f in self.reguly() if r == "missing_tag"}
        self.assertEqual(tagi, {"Baza Wiedzy/Instrukcja.md"})

    def test_osierocona_notatka(self) -> None:
        sieroty = {f for r, f in self.reguly() if r == "orphan_note"}
        self.assertEqual(sieroty, {"Notatki/Samotna.md"})

    def test_pauzy_z_numerami_linii(self) -> None:
        tekst = "Pierwsza linia\nm\u2014dash\n`kod \u2014 w kodzie`\nen\u2013dash [[Projekt A]]\n"
        (self.sejf / "Notatki" / "Pauzy.md").write_text(tekst, encoding="utf-8")
        self.assertIn(("forbidden_dash", "Notatki/Pauzy.md", "linie: 2, 4"), self.audyt())

    def test_brak_pauz_w_czystym_sejfie(self) -> None:
        self.assertNotIn("forbidden_dash", {r for r, _ in self.reguly()})


class TestLimituPamieci(MiniSejf):
    def zapisz_pamiec(self, rozmiar: int) -> None:
        agents = self.root / ".agents"
        agents.mkdir(exist_ok=True)
        (agents / "MEMORY.md").write_bytes(b"a" * rozmiar)

    def test_pamiec_w_limicie(self) -> None:
        self.zapisz_pamiec(vault_lint.MEMORY_MAX_BYTES)
        self.assertNotIn("memory_too_large", {r for r, _ in self.reguly()})

    def test_pamiec_ponad_limit(self) -> None:
        self.zapisz_pamiec(vault_lint.MEMORY_MAX_BYTES + 1)
        self.assertIn(("memory_too_large", ".agents/MEMORY.md"), self.reguly())

    def test_files_pyta_tylko_o_wskazane_notatki(self) -> None:
        self.zapisz_pamiec(vault_lint.MEMORY_MAX_BYTES + 1)
        self.assertEqual(self.reguly("--files", "Pulpit.md"), set())


class TestFlagiCli(MiniSejf):
    def test_pelny_audyt_zwraca_1(self) -> None:
        kod, _ = self.uruchom_main()
        self.assertEqual(kod, 1)

    def test_files_zaweza_do_wskazanego_pliku(self) -> None:
        kod, wyjscie = self.uruchom_main("--json", "--files", "Baza Wiedzy/Instrukcja.md")
        self.assertEqual(kod, 1)
        self.assertIn('"missing_tag"', wyjscie)
        self.assertNotIn("Notatki/", wyjscie)

    def test_files_czysty_plik_zwraca_0(self) -> None:
        kod, _ = self.uruchom_main("--files", "Pulpit.md")
        self.assertEqual(kod, 0)

    def test_files_nieistniejacy_plik(self) -> None:
        kod, wyjscie = self.uruchom_main("--files", "Brak.md")
        self.assertEqual(kod, 2)
        self.assertIn("nie ma pliku: Brak.md", wyjscie)

    def test_write_wymaga_fix(self) -> None:
        with self.assertRaises(SystemExit) as blad:
            self.uruchom_main("--write")
        self.assertEqual(blad.exception.code, 2)

    def test_raport_tekstowy(self) -> None:
        _, wyjscie = self.uruchom_main()
        self.assertRegex(wyjscie, r"\nMartwe wikilinki \(1\)\n  Notatki/Martwy\.md:\d+  \[\[Nie Istnieje\]\]\n")
        self.assertIsNone(re.search("[\u2600-\u27bf\U0001f000-\U0001faff]", wyjscie), "raport bez emotek")
        self.assertTrue(self.uruchom_main("--files", "Pulpit.md")[1].endswith("\nBez uwag.\n"))

    @unittest.skipUnless(shutil.which("git"), "brak gita")
    def test_changed_sprawdza_tylko_zmienione(self) -> None:
        def git(*args: str) -> None:
            subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=self.root, check=True, capture_output=True)

        git("init", "-q")
        git("add", ".")
        stara = "2020-01-01T12:00:00"
        with mock.patch.dict(os.environ, {"GIT_AUTHOR_DATE": stara, "GIT_COMMITTER_DATE": stara}):
            git("commit", "-qm", "start")

        kod, wyjscie = self.uruchom_main("--changed")
        self.assertEqual(kod, 0)
        self.assertIn("Sprawdzone notatki: 0", wyjscie)

        (self.sejf / "Notatki" / "Nowa.md").write_text("Link [[Zgubiony]]\n", encoding="utf-8")
        kod, wyjscie = self.uruchom_main("--changed", "--json")
        self.assertEqual(kod, 1)
        self.assertIn("Notatki/Nowa.md", wyjscie)
        self.assertIn("[[Zgubiony]]", wyjscie)
        self.assertNotIn("Notatki/Martwy.md", wyjscie)

        # Polskie znaki w ścieżce i świeży commit (np. z wtyczki Obsidian Git).
        (self.sejf / "Notatki" / "Żółta łódź.md").write_text("Link [[Zatopiony]]\n", encoding="utf-8")
        self.assertIn("[[Zatopiony]]", self.uruchom_main("--changed", "--json")[1])
        git("add", ".")
        git("commit", "-qm", "vault backup")
        _, wyjscie = self.uruchom_main("--changed", "--json")
        self.assertIn("[[Zatopiony]]", wyjscie)
        self.assertNotIn("Notatki/Martwy.md", wyjscie)


class TestDanychWrazliwych(unittest.TestCase):
    # Numery przykładowe z dokumentacji, nie należą do nikogo.
    PESEL = "44051401359"
    KONTO = "61 1090 1014 0000 0712 1981 2874"

    def test_znajduje_i_maskuje(self) -> None:
        for tekst, wynik in [
            (f"PESEL: {self.PESEL}.", ["PESEL ***59"]),
            (f"konto {self.KONTO}, dalej", ["numer konta ***2874"]),
            (f"PL{self.KONTO}".replace(" ", ""), ["numer konta ***2874"]),
        ]:
            with self.subTest(tekst=tekst):
                self.assertEqual(vault_lint.znajdz_dane_wrazliwe(tekst), wynik)

    def test_pomija_inne_liczby(self) -> None:
        for tekst in ["44051401358", f"x{self.PESEL}", f"0.{self.PESEL}", f"1{self.PESEL}", "tel. 123 456 789", "61109010140000071219812875"]:
            with self.subTest(tekst=tekst):
                self.assertEqual(vault_lint.znajdz_dane_wrazliwe(tekst), [])


class TestNotatkiDziennejIWyjatkow(MiniSejf):
    def test_brak_dzisiejszej_notatki(self) -> None:
        dzienne = self.sejf / "Daily Notes"
        dzienne.mkdir()
        self.assertNotIn("missing_daily", {r for r, _ in self.reguly()})
        (dzienne / "2020-01-01.md").write_text("[[Projekt A]]\n", encoding="utf-8")
        self.assertIn("missing_daily", {r for r, _ in self.reguly()})
        (dzienne / f"{date.today().isoformat()}.md").write_text("[[Projekt A]]\n", encoding="utf-8")
        self.assertNotIn("missing_daily", {r for r, _ in self.reguly()})

    def zapisz_wyjatki(self, tekst: str) -> None:
        (self.root / ".agents").mkdir(exist_ok=True)
        (self.root / ".agents" / "sejf-wyjatki.txt").write_text(tekst, encoding="utf-8")

    def test_wyjatek_wylacza_tylko_wskazana_regule(self) -> None:
        self.zapisz_wyjatki("# komentarz\ndead_link  Notatki/*\n")
        reguly = self.reguly()
        self.assertNotIn(("dead_link", "Notatki/Martwy.md"), reguly)
        self.assertIn(("pulpit_backlink", "Notatki/Martwy.md"), reguly)

    def test_bledny_wyjatek_jest_zglaszany(self) -> None:
        self.zapisz_wyjatki("literowka  Notatki/*\n")
        kod, wyjscie = self.uruchom_main()
        self.assertEqual(kod, 2)
        self.assertIn("nieznana reguła", wyjscie)


class TestPodpowiedzi(MiniSejf):
    def test_martwy_link_dostaje_najblizsza_nazwe(self) -> None:
        (self.sejf / "Notatki" / "Nowa.md").write_text("x\n[[Projekty/Projekt-B]] [[Projekt A.m4a]]\n", encoding="utf-8")
        martwe = [(u["line"], u["detail"], u.get("suggestion")) for u in self.uwagi() if u["rule"] == "dead_link" and u["file"] == "Notatki/Nowa.md"]
        self.assertEqual(martwe, [(2, "[[Projekty/Projekt-B]]", "Projekty/Projekt A"), (2, "[[Projekt A.m4a]]", None)])


class TestZamianyPauz(MiniSejf):
    def test_zamienia_tylko_w_prozie(self) -> None:
        self.assertEqual(vault_lint.zamien_pauzy("Ala \u2014 kot, str. 2\u20133"), "Ala - kot, str. 2-3")
        for bez_zmian in [
            "`a \u2014 b`", "[[Plik \u2013 x]]", "[t](a\u2013b.md)", "https://x.pl/a\u2013b",
            "\u2014 Cześć", "> \u2014 Cześć", "1. \u2014 Cześć",
        ]:
            with self.subTest(linia=bez_zmian):
                self.assertEqual(vault_lint.zamien_pauzy(bez_zmian), bez_zmian)

    def test_zapis_dopiero_z_write(self) -> None:
        plik = self.sejf / "Notatki" / "Pauzy.md"
        przed = "a \u2014 b\r\n```\r\nx \u2014 y\r\n```\r\nkoniec".encode()
        plik.write_bytes(przed)
        kod, wyjscie = self.uruchom_main("--fix")
        self.assertEqual((kod, plik.read_bytes()), (0, przed))
        self.assertIn("Notatki/Pauzy.md:1\n", wyjscie)
        self.uruchom_main("--fix", "--write")
        self.assertEqual(plik.read_bytes(), "a - b\r\n```\r\nx \u2014 y\r\n```\r\nkoniec".encode())


if __name__ == "__main__":
    unittest.main()
