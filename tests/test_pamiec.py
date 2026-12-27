"""Pamięć agenta: krótki indeks ładowany hookiem SessionStart."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parent.parent
LIMIT_HOOKA = 10_000  # znaki: powyżej Claude Code nie dokleja całego wyniku


class TestPamieci(unittest.TestCase):
    def setUp(self):
        ustawienia = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        self.polecenie = ustawienia["hooks"]["SessionStart"][0]["hooks"][0]["command"]

    @unittest.skipIf(os.name == "nt" or not shutil.which("sh"), "wymaga sh")
    def test_hook_wypisuje_cala_pamiec(self):
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(ROOT)}
        wynik = subprocess.run(["sh", "-c", self.polecenie], env=env, capture_output=True, text=True, encoding="utf-8", check=True).stdout
        self.assertIn((ROOT / ".agents" / "MEMORY.md").read_text(encoding="utf-8"), wynik)
        self.assertLess(len(wynik), LIMIT_HOOKA)

    def test_pamiec_bez_dziennika(self):
        self.assertNotIn("Historia Zmian", (ROOT / ".agents" / "MEMORY.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
