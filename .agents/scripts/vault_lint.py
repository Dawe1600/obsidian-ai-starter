#!/usr/bin/env python3
"""
vault_lint.py - Linter higieny i spójności sejfu Obsidian.
Weryfikuje regułę Pulpitu, martwe wikilinki (notatki i załączniki), osierocone notatki,
brakujące tagi (inline oraz YAML frontmatter), błędy składni Mermaid, zakazane pauzy,
numery PESEL i kont bankowych oraz brak dzisiejszej notatki.
Stałe wyjątki: `.agents/sejf-wyjatki.txt` (w linii nazwa reguły i wzorzec ścieżki).
Zero zewnętrznych zależności: używa wyłącznie biblioteki standardowej Pythona 3.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from datetime import date
import fnmatch
import json
from pathlib import Path
import re
import subprocess
import sys

# Zapewnienie poprawnego kodowania UTF-8 na konsoli Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

WYKLUCZONE_KATALOGI_SYSTEMOWE = {".obsidian", ".trash", ".git"}
REGULA_TAGOW_FOLDERY = {"projekty", "baza wiedzy"}
MEMORY_MAX_BYTES = 9216  # 9 KB: Claude Code ucina wynik hooka SessionStart powyżej 10 000 znaków
FOLDER_DZIENNY = "Daily Notes"
PLIK_WYJATKOW = "sejf-wyjatki.txt"

# 26 cyfr ciągiem albo w grupach 2 + 6x4 z jednakowym separatorem, opcjonalnie z prefiksem PL.
_KONTO = re.compile(r"(?<!\w)(?<!\d[.,])(?:PL ?)?(\d{2}([ -]?)\d{4}(?:\2\d{4}){5})(?!\w)", re.IGNORECASE)
_PESEL = re.compile(r"(?<!\w)(?<!\d[.,])\d{11}(?!\w)")

# Nazwy reguł i nagłówki w kolejności raportu.
SEKCJE_RAPORTU = [
    ("sensitive_data", "🔒 Dane wrażliwe (PESEL, numer konta)"),
    ("pulpit_backlink", "🚨 Naruszenia reguły Pulpitu (linki zwrotne do Pulpitu)"),
    ("dead_link", "⚠️  Martwe wikilinki (wskazują na nieistniejące pliki)"),
    ("orphan_note", "🏝️  Osierocone notatki (brak linków przychodzących i wychodzących)"),
    ("missing_tag", "🏷️  Brakujące tagi w Projektach / Bazie Wiedzy"),
    ("empty_file", "📄 Puste notatki"),
    ("mermaid_label", "📊 Błędy składni Mermaid - niecytowane nawiasy w etykietach |...|"),
    ("forbidden_dash", "✏️  Zakazane znaki pauzy/półpauzy (m-dash / en-dash)"),
    ("missing_daily", "📅 Brak dzisiejszej notatki"),
    ("memory_too_large", "🧠 Przekroczony limit rozmiaru pamięci (.agents/MEMORY.md > 9 KB)"),
    ("read_error", "❌ Błędy odczytu plików"),
]


@dataclass(frozen=True)
class LintIssue:
    rule: str
    file: str
    detail: str


@dataclass
class VaultIndex:
    sejf_dir: Path
    md_files: list[Path] = field(default_factory=list)
    by_rel_path: dict[str, Path] = field(default_factory=dict)
    by_name: dict[str, list[Path]] = field(default_factory=dict)


def znajdz_sejf_dir() -> Path:
    """Wykrywa katalog sejfu względem skryptu lub bieżącego katalogu."""
    skrypt_dir = Path(__file__).resolve().parent
    root_dir = skrypt_dir.parents[1]
    sejf_dir = root_dir / "sejf"
    if not sejf_dir.exists():
        sejf_dir = Path.cwd() / "sejf"
    return sejf_dir


def czy_ignorowany(rel_posix: str, wzorce: list[str]) -> bool:
    """Sprawdza, czy ścieżka względna pasuje do któregokolwiek wzorca wykluczeń."""
    rel_lower = rel_posix.lower()
    return any(fnmatch.fnmatch(rel_lower, w.lower()) for w in wzorce)


def zbuduj_indeks(sejf_dir: Path, ignore_patterns: list[str]) -> VaultIndex:
    """Indeksuje wszystkie pliki w sejfie (notatki .md oraz załączniki binarne/media)."""
    index = VaultIndex(sejf_dir=sejf_dir)

    for plik in sorted(sejf_dir.rglob("*")):
        if not plik.is_file():
            continue
        rel_parts = plik.relative_to(sejf_dir).parts
        if any(part in WYKLUCZONE_KATALOGI_SYSTEMOWE for part in rel_parts):
            continue

        rel_posix = plik.relative_to(sejf_dir).as_posix()
        rel_lower = rel_posix.lower()

        index.by_rel_path[rel_lower] = plik
        if plik.suffix.lower() == ".md":
            rel_bez_ext = rel_lower[:-3]
            index.by_rel_path[rel_bez_ext] = plik
            index.by_name.setdefault(plik.stem.lower(), []).append(plik)
            if not czy_ignorowany(rel_posix, ignore_patterns):
                index.md_files.append(plik)
        else:
            index.by_name.setdefault(plik.name.lower(), []).append(plik)

    return index


def iteruj_linie_poza_kodem(tresc: str):
    """Generator zwracający (nr_linii, linia_bez_inline_code) z zachowaniem dokładnych numerów linii."""
    w_bloku_kodu = False
    for nr_linii, linia in enumerate(tresc.splitlines(), start=1):
        if re.match(r"^\s*(?:```|~~~)", linia):
            w_bloku_kodu = not w_bloku_kodu
            continue
        if w_bloku_kodu:
            continue
        bez_inline = re.sub(r"`[^`\n]+`", "", linia)
        yield nr_linii, bez_inline


def wyciagnij_wikilinki(tresc: str) -> list[str]:
    """Zwraca listę celów wikilinków (bez aliasów i kotwic), ignorując bloki kodu."""
    wyniki: list[str] = []
    for _, linia in iteruj_linie_poza_kodem(tresc):
        znalezione = re.findall(r"\[\[([^\]\|#\n]+)(?:#[^\]\|\n]+)?(?:\|[^\]\n]+)?\]\]", linia)
        wyniki.extend(z.strip() for z in znalezione if z.strip())
    return wyniki


def ma_tagi_yaml(tresc: str) -> bool:
    """Sprawdza, czy YAML frontmatter definiuje niepuste pole tags."""
    if not tresc.startswith("---"):
        return False
    linie = tresc.splitlines()
    if len(linie) < 3 or linie[0].strip() != "---":
        return False

    frontmatter: list[str] = []
    for linia in linie[1:]:
        if linia.strip() == "---":
            break
        frontmatter.append(linia)
    else:
        return False

    for i, linia in enumerate(frontmatter):
        m = re.match(r"^\s*tags\s*:\s*(.*)$", linia, re.IGNORECASE)
        if not m:
            continue
        wartosc = m.group(1).strip()
        if wartosc and wartosc != "[]":
            return True
        for kolejna in frontmatter[i + 1 :]:
            if re.match(r"^\s*-\s+\S+", kolejna):
                return True
            if kolejna.strip() and not kolejna.startswith((" ", "\t")):
                break
    return False


def ma_tagi(tresc: str) -> bool:
    """Sprawdza czy notatka zawiera tag w YAML frontmatter lub inline (#tag)."""
    if ma_tagi_yaml(tresc):
        return True
    for _, linia in iteruj_linie_poza_kodem(tresc):
        if re.match(r"^\s*#{1,6}\s+", linia):
            continue
        if re.search(r"(?:^|\s)#[a-zA-Z0-9_\-\/ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]+(?=\s|$|[.,;:!?])", linia):
            return True
    return False


def rozwiaz_link(cel: str, index: VaultIndex) -> list[Path]:
    """Rozwiązuje cel wikilinku do listy pasujących plików w indeksie sejfu."""
    norm = cel.replace("\\", "/").strip().lower()
    if norm in index.by_rel_path:
        return [index.by_rel_path[norm]]

    if norm.endswith(".md") and norm[:-3] in index.by_rel_path:
        return [index.by_rel_path[norm[:-3]]]

    nazwa = Path(norm).name
    if nazwa in index.by_name:
        return index.by_name[nazwa]

    if nazwa.endswith(".md") and nazwa[:-3] in index.by_name:
        return index.by_name[nazwa[:-3]]

    return []


def sprawdz_mermaid_i_pauzy(tresc: str) -> tuple[list[tuple[int, str]], list[int]]:
    """Wykrywa niecytowane nawiasy w etykietach krawędzi Mermaid oraz zakazane pauzy z dokładnymi numerami linii."""
    bledy_mermaid: list[tuple[int, str]] = []
    bledy_pauz: list[int] = []
    w_bloku_kodu = False
    w_bloku_mermaid = False

    for nr_linii, linia in enumerate(tresc.splitlines(), start=1):
        if re.match(r"^\s*```mermaid\b", linia, re.IGNORECASE):
            w_bloku_kodu = True
            w_bloku_mermaid = True
            continue
        if re.match(r"^\s*(?:```|~~~)", linia):
            w_bloku_kodu = not w_bloku_kodu
            if not w_bloku_kodu:
                w_bloku_mermaid = False
            continue

        if w_bloku_mermaid:
            for etykieta in re.findall(r"\|([^|\n]+)\|", linia):
                s = etykieta.strip()
                if ("(" in s or ")" in s) and not (s.startswith('"') and s.endswith('"')):
                    bledy_mermaid.append((nr_linii, s))
            continue

        if not w_bloku_kodu:
            bez_inline = re.sub(r"`[^`\n]+`", "", linia)
            if "\u2014" in bez_inline or "\u2013" in bez_inline:
                bledy_pauz.append(nr_linii)

    return bledy_mermaid, bledy_pauz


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
    """Zwraca zamaskowane opisy numerów PESEL i kont, nigdy pełne numery."""
    wyniki: list[str] = []
    for m in _KONTO.finditer(linia):
        cyfry = re.sub(r"\D", "", m.group(1))
        if czy_konto(cyfry):
            wyniki.append(f"numer konta ***{cyfry[-4:]}")
    wyniki.extend(f"PESEL ***{m.group()[-2:]}" for m in _PESEL.finditer(linia) if czy_pesel(m.group()))
    return wyniki


def wczytaj_wyjatki(sejf_dir: Path) -> list[tuple[str, str]]:
    """Czyta stałe wyjątki: w linii nazwa reguły (`*` = wszystkie) i wzorzec ścieżki, `#` to komentarz."""
    plik = sejf_dir.parent / ".agents" / PLIK_WYJATKOW
    if not plik.is_file():
        return []
    wyjatki: list[tuple[str, str]] = []
    for nr, linia in enumerate(plik.read_text(encoding="utf-8").splitlines(), start=1):
        linia = linia.strip()
        if not linia or linia.startswith("#"):
            continue
        czesci = linia.split(None, 1)
        if len(czesci) != 2:
            raise ValueError(f"{PLIK_WYJATKOW}, linia {nr}: po nazwie reguły brakuje wzorca ścieżki")
        if czesci[0] != "*" and czesci[0] not in dict(SEKCJE_RAPORTU):
            raise ValueError(f"{PLIK_WYJATKOW}, linia {nr}: nieznana reguła '{czesci[0]}'")
        wyjatki.append((czesci[0], czesci[1]))
    return wyjatki


def _git_z(katalog: Path, *args: str) -> list[str]:
    """Uruchamia Gita i dzieli wynik po NUL (z -z ścieżki z polskimi znakami nie są cytowane)."""
    wynik = subprocess.run(["git", *args], cwd=katalog, capture_output=True, text=True, encoding="utf-8", check=True)
    return wynik.stdout.split("\0")


def wykryj_zmienione_pliki(sejf_dir: Path) -> set[Path]:
    """Zwraca pliki .md niezacommitowane oraz zacommitowane w ostatnich 24 godzinach.

    Wtyczka Obsidian Git sama robi commity, więc sam `git status` pomijałby świeże edycje.
    """
    try:
        korzen = Path(_git_z(sejf_dir, "rev-parse", "--show-toplevel")[0].strip())
        status = _git_z(sejf_dir, "status", "--porcelain", "-z", "-uall", "--", ".")
    except (OSError, subprocess.CalledProcessError):
        return set()

    sciezki: list[str] = []
    wpisy = iter(status)
    for wpis in wpisy:
        if len(wpis) < 4:
            continue
        if "R" in wpis[:2] or "C" in wpis[:2]:
            next(wpisy, None)  # stara nazwa przeniesionego pliku to osobny wpis
        if "D" not in wpis[:2]:
            sciezki.append(wpis[3:])
    try:
        sciezki += _git_z(sejf_dir, "log", "--since=24.hours", "--diff-filter=d", "--name-only", "--format=", "-z", "--", ".")
    except (OSError, subprocess.CalledProcessError):
        pass  # repozytorium bez commitów

    kandydaci = {(korzen / s.strip("\n")).resolve() for s in sciezki if s.strip("\n")}
    return {k for k in kandydaci if k.suffix.lower() == ".md" and k.is_file()}


def normalizuj_celowe_pliki(sejf_dir: Path, raw_paths: list[str]) -> set[Path]:
    """Rozwiązuje ścieżki z --files względem CWD lub katalogu sejfu."""
    sejf_res = sejf_dir.resolve()
    wynik: set[Path] = set()
    for raw in raw_paths:
        p = Path(raw)
        if not p.is_absolute():
            if (Path.cwd() / p).exists():
                p = Path.cwd() / p
            else:
                p = sejf_res / p
        p_res = p.resolve()
        if p_res.is_file() and p_res.suffix.lower() == ".md":
            wynik.add(p_res)
    return wynik


def audytuj_sejf(
    sejf_dir: Path,
    ignore_patterns: list[str] | None = None,
    target_files: set[Path] | None = None,
) -> tuple[VaultIndex, list[LintIssue]]:
    """Przeprowadza pełny audyt sejfu i zwraca indeks oraz listę wykrytych uwag."""
    wzorce = ignore_patterns or []
    index = zbuduj_indeks(sejf_dir, wzorce)
    issues: list[LintIssue] = []

    if not index.md_files:
        return index, issues

    md_set = set(index.md_files)
    linki_wychodzace: dict[Path, set[Path]] = {p: set() for p in index.md_files}
    linki_przychodzace: dict[Path, set[Path]] = {p: set() for p in index.md_files}

    for plik in index.md_files:
        rel_path = plik.relative_to(sejf_dir).as_posix()
        try:
            tresc = plik.read_text(encoding="utf-8")
        except Exception as exc:
            issues.append(LintIssue("read_error", rel_path, str(exc)))
            continue

        if not tresc.strip():
            issues.append(LintIssue("empty_file", rel_path, "Pusty plik"))
            continue

        wikilinki = wyciagnij_wikilinki(tresc)

        # 1. Reguła Pulpitu (brak linków zwrotnych do Pulpitu z notatek podrzędnych)
        if plik.name.lower() != "pulpit.md":
            for link in wikilinki:
                cel_norm = link.replace("\\", "/").strip().lower()
                if cel_norm in ("pulpit", "pulpit.md", "sejf/pulpit", "sejf/pulpit.md"):
                    issues.append(LintIssue("pulpit_backlink", rel_path, f"[[{link}]]"))

        # 2. Weryfikacja wikilinków (notatki + załączniki)
        for link in wikilinki:
            cele = rozwiaz_link(link, index)
            if not cele:
                issues.append(LintIssue("dead_link", rel_path, f"[[{link}]]"))
                continue

            for docelowy in cele:
                if docelowy in md_set:
                    linki_wychodzace[plik].add(docelowy)
                    linki_przychodzace[docelowy].add(plik)

        # 3. Wymóg tagów w folderach Projekty i Baza Wiedzy (również w podfolderach)
        foldery_sciezki = {p.lower() for p in plik.relative_to(sejf_dir).parts[:-1]}
        if foldery_sciezki & REGULA_TAGOW_FOLDERY:
            if not ma_tagi(tresc):
                issues.append(LintIssue("missing_tag", rel_path, "Brak tagu (#tag lub YAML tags)"))

        # 4. Dane wrażliwe (także w blokach kodu)
        for nr_linii, linia in enumerate(tresc.splitlines(), start=1):
            for opis in znajdz_dane_wrazliwe(linia):
                issues.append(LintIssue("sensitive_data", rel_path, f"linia {nr_linii}: {opis}"))

        # 5. Składnia Mermaid oraz zakaz pauz/półpauz
        m_err, p_err = sprawdz_mermaid_i_pauzy(tresc)
        for nr_linii, etykieta in m_err:
            issues.append(LintIssue("mermaid_label", rel_path, f"linia {nr_linii}: |{etykieta}|"))
        if p_err:
            linie_str = ", ".join(map(str, p_err))
            issues.append(LintIssue("forbidden_dash", rel_path, f"linie: {linie_str}"))

    # 6. Osierocone notatki (brak linków przychodzących i wychodzących)
    for plik in index.md_files:
        if plik.name.lower() == "pulpit.md":
            continue
        if not linki_przychodzace[plik] and not linki_wychodzace[plik]:
            issues.append(LintIssue("orphan_note", plik.relative_to(sejf_dir).as_posix(), "Brak powiązań"))

    if target_files is not None:
        sejf_res = sejf_dir.resolve()
        target_rel: set[str] = set()
        for p in target_files:
            try:
                target_rel.add(p.resolve().relative_to(sejf_res).as_posix().lower())
            except ValueError:
                continue
        issues = [i for i in issues if i.file.lower() in target_rel]

    # 7. Brak dzisiejszej notatki (tylko gdy w sejfie są już notatki dzienne)
    dzienne = sejf_dir / FOLDER_DZIENNY
    dzisiejsza = f"{date.today().isoformat()}.md"
    if any(dzienne.glob("????-??-??.md")) and not (dzienne / dzisiejsza).is_file():
        issues.append(LintIssue("missing_daily", f"{FOLDER_DZIENNY}/{dzisiejsza}", "utwórz przez: python .agents/scripts/daily_note.py"))

    # 8. Limit rozmiaru .agents/MEMORY.md (zawsze sprawdzany, koszt ~0.1 ms)
    memory_file = sejf_dir.parent / ".agents" / "MEMORY.md"
    if memory_file.is_file():
        size = memory_file.stat().st_size
        if size > MEMORY_MAX_BYTES:
            kb = size / 1024
            limit_kb = MEMORY_MAX_BYTES / 1024
            issues.append(
                LintIssue(
                    "memory_too_large",
                    ".agents/MEMORY.md",
                    f"{kb:.1f} KB > limit {limit_kb:.0f} KB (przenieś szczegóły do notatek w sejfie lub do .agents/memory/)",
                )
            )

    wyjatki = wczytaj_wyjatki(sejf_dir)
    issues = [i for i in issues if not any(r in ("*", i.rule) and czy_ignorowany(i.file, [w]) for r, w in wyjatki)]
    return index, issues


def drukuj_raport(index: VaultIndex, issues: list[LintIssue]) -> None:
    """Formatuje czytelny raport audytu na wyjście standardowe."""
    print("=" * 60)
    print(" 🔍 RAPORT AUDYTU SEJFU OBSIDIAN (Vault Lint)")
    print("=" * 60)
    print(f"📁 Przeskanowano notatek: {len(index.md_files)}")
    print(f"📂 Ścieżka sejfu: {index.sejf_dir}")
    print("-" * 60)

    if not issues:
        print("✨ Gratulacje! Twój sejf jest w 100% czysty i zgodny ze standardami:")
        print("   - Zero naruszeń reguły Pulpitu (czysty graf powiązań).")
        print("   - Wszystkie wikilinki (notatki i załączniki) wskazują na istniejące pliki.")
        print("   - Brak osieroconych notatek i pustych plików.")
        print("   - Projekty i baza wiedzy posiadają spójne tagi.")
        print("   - Brak błędów składni etykiet Mermaid i zakazanych pauz.")
        print("   - Brak numerów PESEL i kont bankowych.")
        print("=" * 60)
        return

    pogrupowane: dict[str, list[LintIssue]] = {}
    for issue in issues:
        pogrupowane.setdefault(issue.rule, []).append(issue)

    for rule, naglowek in SEKCJE_RAPORTU:
        lista = pogrupowane.get(rule, [])
        if not lista:
            continue
        print(f"\n{naglowek} ({len(lista)}):")
        for item in lista:
            print(f"   * {item.file} -> {item.detail}")

    print("\n" + "=" * 60)
    print(f"Łącznie wykryto uwag: {len(issues)}")
    print("=" * 60)


def parsuj_argumenty(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Linter higieny i spójności sejfu Obsidian.")
    parser.add_argument("--path", type=Path, default=None, help="Ścieżka do katalogu sejfu (domyślnie wykrywana automatycznie).")
    parser.add_argument("--ignore", action="append", default=[], help="Wzorzec ścieżki względnej do pominięcia (można podać wielokrotnie).")
    parser.add_argument("--files", nargs="+", default=[], help="Sprawdź wyłącznie wskazane pliki .md.")
    parser.add_argument("--changed", action="store_true", help="Sprawdź wyłącznie zmienione lub nowe pliki .md (niezacommitowane i z commitów z ostatnich 24 h).")
    parser.add_argument("--json", action="store_true", help="Zwróć wynik audytu w formacie JSON.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parsuj_argumenty(argv)
    sejf_dir = args.path if args.path else znajdz_sejf_dir()

    if not sejf_dir.exists():
        print(f"❌ Błąd: Katalog sejfu nie istnieje: {sejf_dir}")
        return 1

    target_files: set[Path] | None = None
    if args.files or args.changed:
        target_files = set()
        if args.files:
            target_files |= normalizuj_celowe_pliki(sejf_dir, args.files)
        if args.changed:
            target_files |= wykryj_zmienione_pliki(sejf_dir)
        if not target_files:
            if args.json:
                print(json.dumps({"vault": str(sejf_dir), "scanned_notes": 0, "issue_count": 0, "issues": []}, ensure_ascii=False, indent=2))
            else:
                print("✨ Brak zmienionych lub wskazanych plików .md do sprawdzenia.")
            return 0

    try:
        index, issues = audytuj_sejf(sejf_dir, ignore_patterns=args.ignore, target_files=target_files)
    except ValueError as exc:
        print(f"❌ Błąd: {exc}")
        return 1

    if args.json:
        payload = {
            "vault": str(sejf_dir),
            "scanned_notes": len(index.md_files),
            "issue_count": len(issues),
            "issues": [{"rule": i.rule, "file": i.file, "detail": i.detail} for i in issues],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        drukuj_raport(index, issues)

    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
