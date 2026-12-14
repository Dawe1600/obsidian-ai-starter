"""Reguły pracy mają jedno źródło: .agents/AGENTS.md (issue #3).

SOUL.md (ton), MEMORY.md (fakty o użytkowniku) i skille nie powtarzają reguł,
tylko odsyłają do sekcji AGENTS.md.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ROOT / ".agents"

# Frazy charakterystyczne dla reguł pracy (małe litery).
FRAZY_REGUL = {
    "zakaz zmyślania": ["zakaz zmyślania", "zakaz halucyn"],
    "domyślny zapis w sejfie": ["domyślny zapis"],
    "reguła pulpitu": ["linkowania z powrotem do", "nie linkują wstecz", "linkuje wyłącznie do głównych hubów", "łączy się wyłącznie z głównymi hubami"],
    "zakaz pauz": ["m-dash", "półpauz"],
    "bezpieczeństwo danych": ["bez wyraźnego polecenia"],
}


def czytaj(rel: str) -> str:
    return (AGENTS / rel).read_text(encoding="utf-8").lower()


class JednoZrodloRegul(unittest.TestCase):
    def test_agents_md_zawiera_wszystkie_reguly(self):
        tresc = czytaj("AGENTS.md")
        for regula, frazy in FRAZY_REGUL.items():
            with self.subTest(regula=regula):
                self.assertTrue(any(f in tresc for f in frazy), regula)

    def _bez_regul(self, rel: str):
        tresc = czytaj(rel)
        for regula, frazy in FRAZY_REGUL.items():
            for fraza in frazy:
                with self.subTest(plik=rel, fraza=fraza):
                    self.assertNotIn(fraza, tresc, f"{rel} powtarza regułę: {regula}")

    def test_soul_tylko_ton(self):
        self._bez_regul("SOUL.md")

    def test_memory_tylko_fakty(self):
        self._bez_regul("MEMORY.md")

    def test_obsidian_manager_odsyla_do_agents(self):
        self._bez_regul("skills/obsidian-manager/SKILL.md")
        self.assertIn("agents.md", czytaj("skills/obsidian-manager/SKILL.md"))

    def test_setup_nie_wpisuje_regul(self):
        self._bez_regul("skills/setup/SKILL.md")

    def test_odsylacze_pkt_wskazuja_istniejace_punkty(self):
        punkty = set(re.findall(r"^### (\d+)\. ", czytaj("AGENTS.md"), re.M))
        for skill in sorted((AGENTS / "skills").glob("*/SKILL.md")):
            tresc = skill.read_text(encoding="utf-8")
            for nr in re.findall(r"AGENTS\.md`, pkt (\d+)", tresc):
                with self.subTest(skill=skill.parent.name, pkt=nr):
                    self.assertIn(nr, punkty)


if __name__ == "__main__":
    unittest.main()
