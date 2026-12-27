#!/usr/bin/env python3
"""
vault_lint.py - Linter higieny i spójności sejfu Obsidian.

Działa tak samo jak `sejf lint` z https://github.com/Dawe1600/sejf-cli (te same reguły,
opcje i raport), ale nie wymaga budowania: używa wyłącznie biblioteki standardowej Pythona 3.
Celowe różnice: limit MEMORY.md (9 KB) i brak uwagi o dzisiejszej notatce, dopóki w sejfie
nie ma żadnej notatki dziennej.

Stałe wyjątki: .agents/sejf-wyjatki.txt, w linii nazwa reguły (* = wszystkie) i wzorzec ścieżki.
Kod wyjścia: 0 bez uwag, 1 są uwagi, 2 błąd.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date
import json
import os
from pathlib import Path
import re
import subprocess
import sys

# Zapewnienie poprawnego kodowania UTF-8 na konsoli Windows
for _strumien in (sys.stdout, sys.stderr):
    if hasattr(_strumien, "reconfigure"):
        try:
            _strumien.reconfigure(encoding="utf-8")
        except Exception:
            pass

KATALOGI_SYSTEMOWE = {".obsidian", ".trash", ".git"}
FOLDERY_Z_TAGAMI = {"projekty", "baza wiedzy"}
FOLDER_DZIENNY = "Daily Notes"
PLIK_PAMIECI = ".agents/MEMORY.md"
PLIK_WYJATKOW = ".agents/sejf-wyjatki.txt"
MEMORY_MAX_BYTES = 9216  # 9 KB: Claude Code ucina wynik hooka SessionStart powyżej 10 000 znaków

# Nazwy reguł i nagłówki w kolejności raportu.
REGULY = {
    "sensitive_data": "Dane wrażliwe (PESEL, numer konta)",
    "pulpit_backlink": "Linki zwrotne do Pulpitu",
    "dead_link": "Martwe wikilinki",
    "orphan_note": "Osierocone notatki",
    "missing_tag": "Brak tagu w Projektach lub Bazie Wiedzy",
    "empty_file": "Puste notatki",
    "mermaid_label": "Mermaid: nawias w etykiecie bez cudzysłowu",
    "forbidden_dash": "Pauzy i półpauzy",
    "missing_daily": "Brak dzisiejszej notatki",
    "memory_too_large": "Za duży plik pamięci",
    "read_error": "Błędy odczytu",
}


class BladSejfu(Exception):
    """Powód przerwania programu, gotowy do pokazania użytkownikowi."""


@dataclass(frozen=True)
class Uwaga:
    rule: str
    file: str
    detail: str
    line: int | None = None
    suggestion: str | None = None  # najbardziej podobna notatka przy martwym linku


# --- Czytanie Markdownu ---

PROZA, PLOT, KOD, MERMAID = "proza", "płot", "kod", "mermaid"


def linie_tekstu(tekst: str) -> list[str]:
    """Dzieli tylko po LF i CRLF (str.splitlines dzieli też po innych znakach)."""
    linie = tekst.split("\n")
    if linie[-1] == "":
        linie.pop()
    return [linia[:-1] if linia.endswith("\r") else linia for linia in linie]


def oznacz_linie(tekst: str) -> list[tuple[int, str, str]]:
    """Zwraca (numer, linia, miejsce), gdzie miejsce to proza, płot, kod albo mermaid."""
    wynik: list[tuple[int, str, str]] = []
    miejsce = PROZA
    for nr, linia in enumerate(linie_tekstu(tekst), start=1):
        poczatek = linia.lstrip()
        if poczatek.startswith(("```", "~~~")):
            wynik.append((nr, linia, PLOT))
            if miejsce != PROZA:
                miejsce = PROZA
            else:
                miejsce = MERMAID if re.match(r"```mermaid(?!\w)", poczatek, re.I | re.A) else KOD
            continue
        wynik.append((nr, linia, miejsce))
    return wynik


def bez_kodu(linia: str) -> str:
    """Usuwa kod w grawisach."""
    return re.sub(r"`[^`]+`", "", linia)


_WIKILINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")


def wikilinki(linia: str) -> list[str]:
    """Cele wikilinków bez aliasów i kotwic. W tabeli kreska aliasu to `\\|`."""
    cele = (m.strip().strip("\\").strip() for m in _WIKILINK.findall(linia))
    return [cel for cel in cele if cel]


_TAG = re.compile(r"(?<![^ \t])#[\w\-/ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]+(?=[ \t.,;:!?]|$)", re.A)


def ma_tag(linia: str) -> bool:
    return not re.match(r"\s*#{1,6}[ \t]", linia) and bool(_TAG.search(linia))


def ma_tagi_yaml(tekst: str) -> bool:
    """Sprawdza, czy YAML frontmatter ustawia niepuste pole tags."""
    linie = linie_tekstu(tekst)
    if not tekst.startswith("---") or linie[0].strip() != "---":
        return False
    koniec = next((i for i, linia in enumerate(linie[1:], start=1) if linia.strip() == "---"), None)
    if koniec is None:
        return False
    for i in range(1, koniec):
        klucz, dwukropek, wartosc = linie[i].partition(":")
        if not dwukropek or klucz.strip().lower() != "tags":
            continue
        if wartosc.strip() not in ("", "[]"):
            return True
        for linia in linie[i + 1:koniec]:
            if linia.strip().startswith("- "):
                return True
            if linia.strip() and linia[0] not in " \t":
                break
    return False


def zle_etykiety(linia: str) -> list[str]:
    """Etykiety krawędzi Mermaid z nawiasem poza cudzysłowem."""
    etykiety = (m.strip() for m in re.findall(r"\|([^|]+)\|", linia))
    return [e for e in etykiety if ("(" in e or ")" in e) and not (e.startswith('"') and e.endswith('"'))]


# --- Pauzy ---

PAUZY = "\u2014\u2013"


def ma_pauze(tekst: str) -> bool:
    return any(znak in tekst for znak in PAUZY)


# Kod, cele linków i adresy: tu pauza zostaje.
_CHRONIONE = re.compile(r"`[^`]+`|\[\[.*?\]\]|\]\(.*?\)|https?://[^ \t)>|]*")


def _otwiera_linie(przed: str) -> bool:
    """Czy przed pauzą są tylko znaki cytatu i listy (łącznik zrobiłby z niej punkt listy)."""
    if re.search(r"[^0-9 \t>*+\-.)]", przed):
        return False
    return not re.search(r"[0-9]", przed) or (bool(re.search(r"[.)]", przed)) and przed.endswith(" "))


def zamien_pauzy(linia: str) -> str:
    wynik: list[str] = []
    i = 0
    while i < len(linia):
        chronione = _CHRONIONE.match(linia, i)
        if chronione:
            wynik.append(chronione.group())
            i = chronione.end()
            continue
        znak = linia[i]
        wynik.append("-" if znak in PAUZY and not _otwiera_linie(linia[:i]) else znak)
        i += 1
    return "".join(wynik)


def zaplanuj_zamiany(tekst: str) -> list[tuple[int, str, str]]:
    """Zwraca (numer, przed, po) dla linii prozy, w których zmieni się pauza."""
    zamiany = []
    for nr, linia, miejsce in oznacz_linie(tekst):
        if miejsce == PROZA and ma_pauze(linia):
            po = zamien_pauzy(linia)
            if po != linia:
                zamiany.append((nr, linia, po))
    return zamiany


def zastosuj_zamiany(tekst: str, zamiany: list[tuple[int, str, str]]) -> str:
    """Zmienia tylko wskazane linie, z zachowaniem końców linii."""
    surowe = tekst.split("\n")
    for nr, _, po in zamiany:
        surowe[nr - 1] = po + ("\r" if surowe[nr - 1].endswith("\r") else "")
    return "\n".join(surowe)


# --- Dane wrażliwe ---

_START = r"(?:(?<!\w)PL|(?<!\w)(?<!\d[.,]))"
# 26 cyfr ciągiem albo w grupach 2 + 6x4 z jednakowym separatorem; 11 cyfr to kandydat na PESEL.
_NUMER = re.compile(
    _START + r"(?:(?P<konto>\d{2}(?P<sep>[ -]?)\d{4}(?:(?P=sep)\d{4}){5})|(?P<pesel>\d{11}))(?!\w)", re.I | re.A
)


def czy_pesel(cyfry: str) -> bool:
    """Sprawdza cyfrę kontrolną oraz miesiąc (z zakodowanym stuleciem) i dzień."""
    c = [int(z) for z in cyfry]
    suma = sum(w * x for w, x in zip((1, 3, 7, 9, 1, 3, 7, 9, 1, 3), c))
    miesiac, dzien = (c[2] * 10 + c[3]) % 20, c[4] * 10 + c[5]
    return (10 - suma % 10) % 10 == c[10] and 1 <= miesiac <= 12 and 1 <= dzien <= 31


def czy_konto(cyfry: str) -> bool:
    """Suma kontrolna IBAN dla polskiego numeru konta (PL = 2521)."""
    return int(cyfry[2:] + "2521" + cyfry[:2]) % 97 == 1


def znajdz_dane_wrazliwe(linia: str) -> list[str]:
    """Zwraca zamaskowane opisy numerów, nigdy pełne numery."""
    wynik: list[str] = []
    i = 0
    while True:
        m = _NUMER.search(linia, i)
        if not m:
            return wynik
        i = m.start() + 1
        if m["konto"]:
            cyfry = re.sub(r"\D", "", m["konto"])
            if czy_konto(cyfry):
                wynik.append(f"numer konta ***{cyfry[-4:]}")
                i = m.end()
        else:
            i = m.end()
            if czy_pesel(m["pesel"]):
                wynik.append(f"PESEL ***{m['pesel'][-2:]}")


# --- Wyjątki ---

class Wyjatki:
    """Wyjątki od reguł: pary (reguła, wzorzec ścieżki)."""

    def __init__(self, tekst: str = "", pomijane: list[str] | None = None):
        self._pozycje = [("*", self._wzorzec(w)) for w in pomijane or []]
        for nr, linia in enumerate(linie_tekstu(tekst), start=1):
            linia = linia.strip()
            if not linia or linia.startswith("#"):
                continue
            regula, spacja, wzorzec = linia.partition(" ")
            if not spacja:
                raise BladSejfu(f"linia {nr}: po nazwie reguły brakuje wzorca ścieżki")
            if regula != "*" and regula not in REGULY:
                raise BladSejfu(f"linia {nr}: nieznana reguła '{regula}'")
            self._pozycje.append((regula, self._wzorzec(wzorzec.strip())))

    @staticmethod
    def _wzorzec(tekst: str) -> re.Pattern:
        """`*` to dowolny tekst, także z `/`, a `?` to jeden znak."""
        czesci = {"*": ".*", "?": "."}
        return re.compile("".join(czesci.get(z, re.escape(z)) for z in tekst.lower()), re.S)

    def pomija_plik(self, sciezka: str) -> bool:
        return self.pomija("*", sciezka)

    def pomija(self, regula: str, sciezka: str) -> bool:
        return any(r in ("*", regula) and w.fullmatch(sciezka.lower()) for r, w in self._pozycje)


def wczytaj_wyjatki(baza: Path, pomijane: list[str]) -> Wyjatki:
    plik = baza / PLIK_WYJATKOW
    try:
        return Wyjatki(czytaj(plik) if plik.exists() else "", pomijane)
    except UnicodeDecodeError:
        raise BladSejfu(f"{plik.as_posix()} nie jest w UTF-8")
    except BladSejfu as blad:
        raise BladSejfu(f"{plik.as_posix()}, {blad}")


# --- Pliki sejfu i wikilinki ---

def czytaj(plik: Path) -> str:
    """Czyta UTF-8 bez zmiany końców linii."""
    return plik.read_bytes().decode("utf-8")


def czy_markdown(sciezka: str) -> bool:
    return sciezka.lower().endswith(".md")


def bez_rozszerzenia(sciezka: str) -> str:
    return sciezka[:-3] if czy_markdown(sciezka) else sciezka


def nazwa(sciezka: str) -> str:
    return sciezka.rpartition("/")[2]


def _rodzaj(sciezka: str) -> str:
    """Rozszerzenie załącznika albo pusty tekst dla notatki: nagranie nie zastąpi podsumowania."""
    _, kropka, roz = nazwa(sciezka).lower().rpartition(".")
    if not kropka or roz == "md" or not 2 <= len(roz.encode()) <= 4 or " " in roz:
        return ""
    return roz


def _do_porownania(sciezka: str) -> str:
    return bez_rozszerzenia(nazwa(sciezka).lower()).replace("-", " ").replace("_", " ")


def odleglosc(a: str, b: str, limit: int) -> int:
    """Odległość edycyjna albo `limit`, gdy jest co najmniej taka."""
    if abs(len(a) - len(b)) >= limit:
        return limit
    wiersz = list(range(len(b) + 1))
    for i, znak in enumerate(a, start=1):
        poprzedni, wiersz = wiersz, [i]
        for j, inny in enumerate(b):
            wiersz.append(min(poprzedni[j] + (znak != inny), wiersz[j] + 1, poprzedni[j + 1] + 1))
        if min(wiersz) >= limit:
            return limit
    return min(wiersz[-1], limit)


class Sejf:
    """Pliki sejfu i sposób, w jaki trafiają do nich wikilinki."""

    def __init__(self, katalog: Path, wyjatki: Wyjatki):
        self.katalog = katalog
        self.pliki = list(self._przejdz(katalog, ""))
        self.notatki = [p for p in self.pliki if czy_markdown(p) and not wyjatki.pomija_plik(p)]
        self._wg_sciezki: dict[str, str] = {}
        self._wg_nazwy: dict[str, list[str]] = {}
        for p in self.pliki:
            male = p.lower()
            self._wg_sciezki[bez_rozszerzenia(male)] = p
            self._wg_sciezki[male] = p
            self._wg_nazwy.setdefault(bez_rozszerzenia(nazwa(male)), []).append(p)

    def _przejdz(self, katalog: Path, prefiks: str):
        with os.scandir(katalog) as wpisy:
            posortowane = sorted(wpisy, key=lambda w: w.name)
        for wpis in posortowane:
            if wpis.name in KATALOGI_SYSTEMOWE:
                continue
            if wpis.is_dir(follow_symlinks=False):
                yield from self._przejdz(Path(wpis.path), f"{prefiks}{wpis.name}/")
            elif wpis.is_file():  # dowiązanie do pliku się liczy, do folderu nie
                yield prefiks + wpis.name

    def rozwiaz(self, cel: str) -> list[str]:
        """Pliki, na które może wskazywać link; pusta lista to martwy link."""
        szukany = bez_rozszerzenia(cel.replace("\\", "/").strip().lower())
        if szukany in self._wg_sciezki:
            return [self._wg_sciezki[szukany]]
        return self._wg_nazwy.get(nazwa(szukany), [])

    def podpowiedz(self, cel: str) -> str | None:
        """Ścieżka o najbardziej podobnej nazwie."""
        szukany = _do_porownania(cel.replace("\\", "/"))
        najlepszy, najblizej = None, max(1, len(szukany) // 5) + 1
        for p in self.pliki:
            if _rodzaj(p) != _rodzaj(cel):
                continue
            ile = odleglosc(szukany, _do_porownania(p), najblizej)
            if ile < najblizej:
                najlepszy, najblizej = p, ile
        return None if najlepszy is None else bez_rozszerzenia(najlepszy)


# --- Audyt ---

def audytuj(sejf: Sejf, wyjatki: Wyjatki, zakres: set[str] | None) -> tuple[int, list[Uwaga]]:
    """Zwraca liczbę sprawdzonych notatek i uwagi. `zakres` to ścieżki małymi literami, None to cały sejf.

    Czyta zawsze wszystkie notatki, bo o osieroceniu decydują linki z pozostałych.
    """
    uwagi: list[Uwaga] = []
    powiazane: set[str] = set()
    notatki = set(sejf.notatki)
    w_zakresie = [p for p in sejf.notatki if zakres is None or p.lower() in zakres]
    sprawdzane = set(w_zakresie)

    for sciezka in sejf.notatki:
        zglaszaj = sciezka in sprawdzane
        try:
            tekst = czytaj(sejf.katalog / sciezka)
        except (OSError, UnicodeDecodeError) as blad:
            if zglaszaj:
                opis = "plik nie jest w UTF-8" if isinstance(blad, UnicodeDecodeError) else str(blad.strerror)
                uwagi.append(Uwaga("read_error", sciezka, opis))
            continue
        if not tekst.strip():
            if zglaszaj:
                uwagi.append(Uwaga("empty_file", sciezka, "pusty plik"))
            continue

        linie = oznacz_linie(tekst)
        for nr, linia, miejsce in linie:
            if miejsce != PROZA or "[[" not in linia:
                continue
            for cel in wikilinki(bez_kodu(linia)):
                if zglaszaj and nazwa(sciezka).lower() != "pulpit.md" and _czy_pulpit(cel):
                    uwagi.append(Uwaga("pulpit_backlink", sciezka, f"[[{cel}]]", nr))
                cele = sejf.rozwiaz(cel)
                if not cele and zglaszaj:
                    uwagi.append(Uwaga("dead_link", sciezka, f"[[{cel}]]", nr, sejf.podpowiedz(cel)))
                for docelowy in cele:
                    if docelowy in notatki:
                        powiazane |= {sciezka, docelowy}
        if zglaszaj:
            uwagi += _sprawdz_tresc(sciezka, tekst, linie)

    for sciezka in w_zakresie:
        if sciezka not in powiazane and sciezka.lower() != "pulpit.md":
            uwagi.append(Uwaga("orphan_note", sciezka, "brak powiązań"))
    return len(w_zakresie), [u for u in uwagi if not wyjatki.pomija(u.rule, u.file)]


def _czy_pulpit(cel: str) -> bool:
    return bez_rozszerzenia(cel.replace("\\", "/").lower()) in ("pulpit", "sejf/pulpit")


def _sprawdz_tresc(sciezka: str, tekst: str, linie: list[tuple[int, str, str]]) -> list[Uwaga]:
    uwagi: list[Uwaga] = []
    wymaga_tagu = bool(FOLDERY_Z_TAGAMI & set(sciezka.lower().split("/")[:-1]))
    otagowana = not wymaga_tagu or ma_tagi_yaml(tekst)
    pauzy: list[str] = []
    for nr, linia, miejsce in linie:
        uwagi += [Uwaga("sensitive_data", sciezka, opis, nr) for opis in znajdz_dane_wrazliwe(linia)]
        if miejsce == MERMAID:
            uwagi += [Uwaga("mermaid_label", sciezka, f"|{e}|", nr) for e in zle_etykiety(linia)]
        if miejsce != PROZA:
            continue
        czysta = bez_kodu(linia)
        otagowana = otagowana or ma_tag(czysta)
        if ma_pauze(czysta):
            pauzy.append(str(nr))
    if not otagowana:
        uwagi.append(Uwaga("missing_tag", sciezka, "brak #tagu i tags w YAML"))
    if pauzy:
        uwagi.append(Uwaga("forbidden_dash", sciezka, f"linie: {', '.join(pauzy)}"))
    return uwagi


def sprawdz_otoczenie(sejf_dir: Path) -> list[Uwaga]:
    """Reguły, które nie dotyczą pojedynczych notatek."""
    uwagi: list[Uwaga] = []
    dzienne = sejf_dir / FOLDER_DZIENNY
    dzisiejsza = f"{date.today().isoformat()}.md"
    if any(dzienne.glob("????-??-??.md")) and not (dzienne / dzisiejsza).exists():
        opis = "utwórz przez: python .agents/scripts/daily_note.py"
        uwagi.append(Uwaga("missing_daily", f"{FOLDER_DZIENNY}/{dzisiejsza}", opis))
    pamiec = sejf_dir.parent / PLIK_PAMIECI
    if pamiec.is_file() and pamiec.stat().st_size > MEMORY_MAX_BYTES:
        opis = f"{pamiec.stat().st_size / 1024:.1f} KB, limit {MEMORY_MAX_BYTES // 1024} KB"
        uwagi.append(Uwaga("memory_too_large", PLIK_PAMIECI, opis))
    return uwagi


# --- Raport ---

def jako_tekst(sejf_dir: Path, sprawdzone: int, uwagi: list[Uwaga]) -> str:
    wynik = [f"Sejf: {sejf_dir.as_posix()}", f"Sprawdzone notatki: {sprawdzone}"]
    for regula, naglowek in REGULY.items():
        grupa = [u for u in uwagi if u.rule == regula]
        if not grupa:
            continue
        wynik += ["", f"{naglowek} ({len(grupa)})"]
        for u in grupa:
            miejsce = u.file if u.line is None else f"{u.file}:{u.line}"
            wynik.append(f"  {miejsce}  {u.detail}")
            if u.suggestion is not None:
                wynik.append(f"    może: [[{u.suggestion}]]")
    wynik += ["", f"Razem uwag: {len(uwagi)}" if uwagi else "Bez uwag."]
    return "\n".join(wynik) + "\n"


def jako_json(sejf_dir: Path, sprawdzone: int, uwagi: list[Uwaga]) -> str:
    dane = {
        "vault": sejf_dir.as_posix(),
        "scanned_notes": sprawdzone,
        "issue_count": len(uwagi),
        "issues": [{k: v for k, v in vars(u).items() if v is not None} for u in uwagi],
    }
    return json.dumps(dane, ensure_ascii=False, indent=2) + "\n"


def napraw_pauzy(sejf: Sejf, wyjatki: Wyjatki, zakres: set[str] | None, zapisz: bool) -> str:
    """Pokazuje zamiany pauz na łączniki, a z `zapisz` także je zapisuje."""
    wynik: list[str] = []
    ile = 0
    for sciezka in sejf.notatki:
        if (zakres is not None and sciezka.lower() not in zakres) or wyjatki.pomija("forbidden_dash", sciezka):
            continue
        plik = sejf.katalog / sciezka
        try:
            tekst = czytaj(plik)
        except UnicodeDecodeError:
            raise BladSejfu(f"plik nie jest w UTF-8: {plik.as_posix()}")
        zamiany = zaplanuj_zamiany(tekst)
        ile += len(zamiany)
        wynik += [f"{sciezka}:{nr}\n  - {przed.strip()}\n  + {po.strip()}\n" for nr, przed, po in zamiany]
        if zapisz and zamiany:
            plik.write_bytes(zastosuj_zamiany(tekst, zamiany).encode("utf-8"))
    if not ile:
        wynik.append("Nie ma pauz do zamiany.\n")
    elif zapisz:
        wynik.append(f"\nZapisano, zmienione linie: {ile}\n")
    else:
        wynik.append(f"\nLinie do zmiany: {ile}. Zapis: ta sama komenda z --write\n")
    return "".join(wynik)


# --- Wiersz poleceń ---

def znajdz_sejf(podany: Path | None) -> Path:
    """Podany katalog, sejf obok tego skryptu albo najbliższy `sejf` obok `.agents` w górę."""
    if podany is not None:
        if not podany.is_dir():
            raise BladSejfu(f"nie ma katalogu: {podany.as_posix()}")
        return podany.resolve()
    tu = Path.cwd().resolve()
    for katalog in (Path(__file__).resolve().parents[2], tu, *tu.parents):
        if (katalog / "sejf").is_dir() and (katalog / ".agents").is_dir():
            return katalog / "sejf"
    raise BladSejfu("nie widzę tu sejfu, podaj --path KATALOG")


def _git(katalog: Path, *args: str) -> str:
    try:
        wynik = subprocess.run(["git", *args], cwd=katalog, capture_output=True, text=True, encoding="utf-8")
    except OSError as blad:
        raise BladSejfu(f"nie udało się uruchomić Gita: {blad.strerror}")
    if wynik.returncode:
        raise BladSejfu(f"Git zgłosił błąd: {wynik.stderr.strip()}")
    return wynik.stdout


def ostatnio_zmienione(sejf_dir: Path) -> set[str]:
    """Ścieżki (małymi literami) plików niezacommitowanych i zacommitowanych w ostatnich 24 godzinach.

    Obsidian Git sam robi commity, więc sam `git status` pomijałby świeże edycje.
    Opcja -z zostawia polskie znaki w ścieżkach bez zmian.
    """
    prefiks = _git(sejf_dir, "rev-parse", "--show-prefix").strip()
    sciezki: list[str] = []
    wpisy = iter(_git(sejf_dir, "status", "--porcelain", "-z", "-uall", "--", ".").split("\0"))
    for wpis in wpisy:
        if len(wpis) < 4:
            continue
        if "R" in wpis[:2] or "C" in wpis[:2]:
            next(wpisy, None)  # stara nazwa przeniesionego pliku to osobny wpis
        if "D" not in wpis[:2]:
            sciezki.append(wpis[3:])
    log = _git(sejf_dir, "log", "--since=24.hours", "--diff-filter=d", "--name-only", "--format=", "-z", "--", ".")
    sciezki += [s.strip() for s in log.split("\0")]
    return {s[len(prefiks):].lower() for s in sciezki if s.startswith(prefiks) and czy_markdown(s)}


def wskazane_pliki(sejf_dir: Path, podane: list[str]) -> set[str]:
    """Ścieżki z --files: najpierw względem bieżącego folderu, potem sejfu."""
    wynik: set[str] = set()
    for podana in podane:
        plik = Path(podana) if Path(podana).exists() else sejf_dir / podana
        if not plik.exists():
            raise BladSejfu(f"nie ma pliku: {podana}")
        try:
            wzgledna = plik.resolve().relative_to(sejf_dir).as_posix()
        except ValueError:
            wzgledna = ""
        if not czy_markdown(wzgledna):
            raise BladSejfu(f"to nie jest notatka z sejfu: {podana}")
        wynik.add(wzgledna.lower())
    return wynik


def parsuj_argumenty(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Linter higieny i spójności sejfu Obsidian.",
        epilog=f"Stałe wyjątki: {PLIK_WYJATKOW}. Kod wyjścia: 0 bez uwag, 1 są uwagi, 2 błąd.",
        allow_abbrev=False,
    )
    parser.add_argument("--changed", action="store_true", help="tylko notatki zmienione od ostatniego commita lub w ostatnich 24 h")
    parser.add_argument("--files", nargs="+", action="extend", default=[], metavar="PLIK", help="tylko wskazane notatki")
    parser.add_argument("--ignore", action="append", default=[], metavar="WZORZEC", help="pomija notatki o pasującej ścieżce (można powtórzyć)")
    parser.add_argument("--json", action="store_true", help="wynik w JSON")
    parser.add_argument("--fix", action="store_true", help="pokazuje, jak zamieni pauzy na łączniki; niczego nie zapisuje")
    parser.add_argument("--write", action="store_true", help="razem z --fix: zapisuje te zamiany")
    parser.add_argument("--path", type=Path, metavar="KATALOG", help="katalog sejfu (domyślnie wykrywany)")
    args = parser.parse_args(argv)
    if args.write and not args.fix:
        parser.error("--write działa tylko razem z --fix")
    if args.fix and args.json:
        parser.error("--fix i --json nie działają razem")
    return args


def wykonaj(args: argparse.Namespace) -> tuple[str, int]:
    """Zwraca tekst do wypisania i kod wyjścia."""
    sejf_dir = znajdz_sejf(args.path)
    wyjatki = wczytaj_wyjatki(sejf_dir.parent, args.ignore)
    zakres: set[str] | None = None
    if args.changed or args.files:
        zakres = ostatnio_zmienione(sejf_dir) if args.changed else set()
        zakres |= wskazane_pliki(sejf_dir, args.files)
    sejf = Sejf(sejf_dir, wyjatki)
    if args.fix:
        return napraw_pauzy(sejf, wyjatki, zakres, args.write), 0
    sprawdzone, uwagi = audytuj(sejf, wyjatki, zakres)
    if not args.files:  # --files pyta tylko o wskazane notatki
        uwagi += sprawdz_otoczenie(sejf_dir)
    raport = jako_json if args.json else jako_tekst
    return raport(sejf_dir, sprawdzone, uwagi), 1 if uwagi else 0


def main(argv: list[str] | None = None) -> int:
    args = parsuj_argumenty(argv)
    try:
        tekst, kod = wykonaj(args)
    except BladSejfu as blad:
        print(f"Błąd: {blad}", file=sys.stderr)
        return 2
    except OSError as blad:
        print(f"Błąd: {blad.strerror}: {blad.filename}", file=sys.stderr)
        return 2
    sys.stdout.write(tekst)
    return kod


if __name__ == "__main__":
    sys.exit(main())
