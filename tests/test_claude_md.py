"""Testy integracji z Claude Code / Claude Desktop (CLAUDE.md i README)."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAUZY = ("\u2014", "\u2013")


def bez_przykladow_pauz(tekst):
    """README celowo pokazuje zakazane znaki w backtickach (opis lintera)."""
    for znak in PAUZY:
        tekst = tekst.replace("`" + znak + "`", "")
    return tekst


class TestClaudeMd(unittest.TestCase):
    def setUp(self):
        self.tresc = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")

    def test_claude_md_importuje_agents_md(self):
        linie = [linia.strip() for linia in self.tresc.splitlines()]
        self.assertIn("@AGENTS.md", linie)

    def test_claude_md_bez_pauz(self):
        for znak in PAUZY:
            self.assertNotIn(znak, self.tresc)


class TestReadmeClaudeDesktop(unittest.TestCase):
    def setUp(self):
        self.readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_sekcja_claude_desktop(self):
        self.assertIn("## 🖥️ Claude Desktop krok po kroku (tryb Code)", self.readme)
        self.assertIn("CLAUDE.md", self.readme)

    def test_przetestowane_sciezki(self):
        self.assertIn("## 🧪 Przetestowane ścieżki", self.readme)

    def test_placeholder_zrzutow_ekranu(self):
        self.assertIn("<!-- ZRZUT EKRANU", self.readme)

    def test_readme_bez_pauz(self):
        tekst = bez_przykladow_pauz(self.readme)
        for znak in PAUZY:
            self.assertNotIn(znak, tekst)


if __name__ == "__main__":
    unittest.main()
