"""Testy integracji z Claude Code / Claude Desktop (CLAUDE.md)."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAUZY = ("\u2014", "\u2013")


class TestClaudeMd(unittest.TestCase):
    def setUp(self):
        self.tresc = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")

    def test_claude_md_importuje_agents_md(self):
        linie = [linia.strip() for linia in self.tresc.splitlines()]
        self.assertIn("@AGENTS.md", linie)

    def test_claude_md_bez_pauz(self):
        for znak in PAUZY:
            self.assertNotIn(znak, self.tresc)


if __name__ == "__main__":
    unittest.main()
