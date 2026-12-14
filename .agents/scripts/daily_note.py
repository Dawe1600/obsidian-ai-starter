#!/usr/bin/env python3
"""
daily_note.py - Generator notatki dziennej.
Wczytuje szablon z sejfu (ten sam, którego używa Obsidian, domyślnie
`sejf/Baza Wiedzy/Szablony/Szablon Notatki Dziennej.md`) i podstawia zmienne
zgodne z core pluginem Obsidian Templates: {{date}}, {{date:FORMAT}}, {{time}},
{{time:FORMAT}} oraz {{title}}. Nazwy dni i miesięcy są po polsku (jak locale `pl`
w Moment.js). Obsługiwane tokeny: YYYY YY MMMM MMM MM M DD D dddd ddd HH H mm ss
oraz [literał]. Folder, format nazwy i szablon brane są z `.obsidian/daily-notes.json`.
Używa wyłącznie wbudowanej biblioteki standardowej Pythona 3 (zero zewnętrznych zależności).
"""

from datetime import datetime
from pathlib import Path
import json
import re
import sys

# Zapewnienie poprawnego kodowania UTF-8 na konsoli Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

DNI_TYGODNIA = [
    "poniedziałek", "wtorek", "środa", "czwartek",
    "piątek", "sobota", "niedziela"
]
DNI_SKROT = ["pon", "wt", "śr", "czw", "pt", "sob", "ndz"]

MIESIACE_MIANOWNIK = [
    "styczeń", "luty", "marzec", "kwiecień", "maj", "czerwiec",
    "lipiec", "sierpień", "wrzesień", "październik", "listopad", "grudzień"
]

# Dopełniacz: używany, gdy tuż przed MMMM stoi dzień (jak w Moment.js pl).
MIESIACE = [
    "stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca",
    "lipca", "sierpnia", "września", "października", "listopada", "grudnia"
]
MIESIACE_SKROT = [
    "sty", "lut", "mar", "kwi", "maj", "cze",
    "lip", "sie", "wrz", "paź", "lis", "gru"
]

DOMYSLNE_USTAWIENIA = {
    "folder": "Daily Notes",
    "format": "YYYY-MM-DD",
    "template": "Baza Wiedzy/Szablony/Szablon Notatki Dziennej",
}
FORMAT_DATY = "YYYY-MM-DD"
FORMAT_CZASU = "HH:mm"

# Tokeny formatu Moment.js (najdłuższe najpierw); [tekst] to literał.
_TOKENY = re.compile(r"\[[^\]]*\]|YYYY|YY|MMMM|MMM|MM|M|DD|D|dddd|ddd|HH|H|mm|ss")
_DZIEN_PRZED = re.compile(r"D{1,2}(?:\[[^\]]*\]|\s)+$")
_ZMIENNA = re.compile(r"\{\{\s*(date|time|title)\s*(?::([^}]*))?\}\}")


def formatuj(chwila: datetime, fmt: str) -> str:
    """Formatuje datę według podzbioru tokenów Moment.js (jak Obsidian)."""
    wartosci = {
        "YYYY": f"{chwila.year:04d}",
        "YY": f"{chwila.year % 100:02d}",
        "MMM": MIESIACE_SKROT[chwila.month - 1],
        "MM": f"{chwila.month:02d}",
        "M": str(chwila.month),
        "DD": f"{chwila.day:02d}",
        "D": str(chwila.day),
        "dddd": DNI_TYGODNIA[chwila.weekday()],
        "ddd": DNI_SKROT[chwila.weekday()],
        "HH": f"{chwila.hour:02d}",
        "H": str(chwila.hour),
        "mm": f"{chwila.minute:02d}",
        "ss": f"{chwila.second:02d}",
    }

    def podstaw_token(m):
        token = m.group(0)
        if token.startswith("["):
            return token[1:-1]
        if token == "MMMM":
            po_dniu = _DZIEN_PRZED.search(fmt[:m.start()])
            return (MIESIACE if po_dniu else MIESIACE_MIANOWNIK)[chwila.month - 1]
        return wartosci[token]

    return _TOKENY.sub(podstaw_token, fmt)


def renderuj_szablon(tekst: str, chwila: datetime, tytul: str) -> str:
    """Podstawia zmienne Obsidian Templates; nieznane zostawia bez zmian."""

    def podstaw_zmienna(m):
        nazwa, fmt = m.group(1), m.group(2)
        if nazwa == "title":
            return tytul
        domyslny = FORMAT_DATY if nazwa == "date" else FORMAT_CZASU
        return formatuj(chwila, fmt.strip() if fmt and fmt.strip() else domyslny)

    return _ZMIENNA.sub(podstaw_zmienna, tekst)


def ustawienia_dzienne(sejf_dir: Path) -> dict:
    """Ustawienia core pluginu Daily Notes; brakujące pola uzupełnia domyślnymi."""
    wynik = dict(DOMYSLNE_USTAWIENIA)
    try:
        dane = json.loads((sejf_dir / ".obsidian" / "daily-notes.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return wynik
    if isinstance(dane, dict):
        wynik.update({k: v for k, v in dane.items() if k in wynik and isinstance(v, str) and v.strip()})
    return wynik


def sciezka_szablonu(sejf_dir: Path) -> Path:
    """Szablon z ustawień Daily Notes Obsidiana, w razie braku domyślny."""
    sciezka = sejf_dir / ustawienia_dzienne(sejf_dir)["template"]
    return sciezka if sciezka.suffix == ".md" else sciezka.with_name(sciezka.name + ".md")


def znajdz_sejf() -> Path:
    """Wykrywa folder sejfu względem położenia skryptu."""
    sejf_dir = Path(__file__).resolve().parents[2] / "sejf"
    return sejf_dir if sejf_dir.exists() else Path.cwd() / "sejf"


def generuj_notatke(sejf_dir: Path, teraz: datetime) -> int:
    ustawienia = ustawienia_dzienne(sejf_dir)
    daily_dir = sejf_dir / ustawienia["folder"]
    data_iso = formatuj(teraz, ustawienia["format"])
    docelowy_plik = daily_dir / f"{data_iso}.md"

    if docelowy_plik.exists():
        print(f"ℹ️  Notatka dzienna na dzień {data_iso} już istnieje:")
        print(f"   -> {docelowy_plik}")
        return 0

    szablon = sciezka_szablonu(sejf_dir)
    if not szablon.is_file():
        print("❌ Nie znaleziono szablonu notatki dziennej:")
        print(f"   -> {szablon}")
        print("   Przywróć plik lub ustaw szablon w Obsidianie (Ustawienia: Notatki dzienne).")
        return 1

    tresc = renderuj_szablon(szablon.read_text(encoding="utf-8"), teraz, data_iso)
    docelowy_plik.parent.mkdir(parents=True, exist_ok=True)
    docelowy_plik.write_text(tresc, encoding="utf-8")
    print("✅ Sukces: Wygenerowano nową notatkę dzienną:")
    print(f"   Plik: {docelowy_plik.name}")
    print(f"   Ścieżka: {docelowy_plik}")
    return 0


if __name__ == "__main__":
    sys.exit(generuj_notatke(znajdz_sejf(), datetime.now()))
