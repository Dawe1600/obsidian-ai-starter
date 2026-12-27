# Sejfmate

Asystent AI pracujący w sejfie Obsidian: prowadzi notatki, zadania i własną pamięć w zwykłych plikach Markdown. To gotowy zestaw plików, który pobierasz i otwierasz w swoim narzędziu agencyjnym, a nie osobna aplikacja.

[English](README.en.md)

[![CI](https://github.com/Dawe1600/sejfmate/actions/workflows/ci.yml/badge.svg)](https://github.com/Dawe1600/sejfmate/actions/workflows/ci.yml)
[![Licencja: MIT](https://img.shields.io/badge/licencja-MIT-green.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-3776AB.svg)](docs/struktura.md#skrypty)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-pl-dark.svg">
  <img alt="Sejfmate: sejf Obsidian, który prowadzi za Ciebie agent AI" src="assets/banner-pl-light.svg" width="100%">
</picture>

## Co potrafi

- **Konfiguracja w rozmowie:** agent pyta o rolę, potrzeby i styl pracy, a potem tworzy foldery, Pulpit i swój profil.
- **Zapis ustaleń:** decyzje, zadania i procedury trafiają do właściwych notatek, a przebieg dnia do notatki dziennej.
- **Pamięć między sesjami:** krótki indeks z profilem i preferencjami, szczegóły w osobnych plikach.
- **Nagrania ze spotkań:** transkrypcja, podsumowanie i lista zadań, jeśli wybrany model odczytuje pliki audio.
- **Kontrola porządku:** linter wykrywa między innymi martwe linki, osierocone notatki, brak tagów oraz numery PESEL i kont.

![Pulpit i drzewo folderów w Obsidianie](assets/pulpit.png)

*Sejf demo z przykładowymi danymi.*

## Szybki start

1. Sklonuj repozytorium albo pobierz ZIP z zakładki [Releases](https://github.com/Dawe1600/sejfmate/releases) i rozpakuj go.

   ```bash
   git clone https://github.com/Dawe1600/sejfmate.git
   ```

2. Otwórz **główny folder** (ten z `.agents/` i `sejf/`) w narzędziu agencyjnym, na przykład Antigravity, OpenCode, Claude Code lub Cursor.
3. Napisz pierwszą wiadomość, na przykład „Cześć, zaczynamy!”. Agent przeprowadzi wywiad w trzech krokach i skonfiguruje sejf. Usunie też folder `assets/` z grafikami tego README.
4. W Obsidianie wybierz „Otwórz folder jako sejf” i wskaż podfolder **`sejf/`**.

Sejfmate przetestowano w Claude Code, w Antigravity na modelu Gemini Flash 3.8 oraz w OpenCode na modelu MiMo-V2.6-Flash Free.

## Jak to działa

```text
sejfmate/
├── .agents/     # reguły, profil, pamięć, skille i skrypty agenta
├── .claude/     # hook pamięci i kopia skilli dla Claude Code
├── sejf/        # notatki: ten folder otwierasz w Obsidianie
├── docs/        # dokumentacja
└── tests/       # testy
```

```mermaid
flowchart LR
    U["Ty"] <-->|"rozmowa"| N["Narzędzie agencyjne"]
    N <-->|"reguły, pamięć, skille"| A[".agents/"]
    N <-->|"odczyt i zapis notatek"| S["sejf/"]
    O["Obsidian"] <-->|"przeglądanie i edycja"| S
```

Pliki agenta leżą w `.agents/`, a notatki w `sejf/`, więc skrypty i reguły nie trafiają do drzewa plików ani do grafu w Obsidianie. Pamięć to indeks `MEMORY.md` i pliki tematyczne czytane w razie potrzeby. W Claude Code indeks wczytuje hook na starcie sesji, w innych narzędziach agent czyta go zgodnie z regułami.

W grafie obowiązuje jedna zasada: Pulpit linkuje tylko do głównych notatek kategorii, a żadna notatka nie linkuje z powrotem do Pulpitu.

![Graf powiązań sejfu demo w Obsidianie](assets/graf.png)

*Sejf demo. Kolory według folderów ustawiono w opcjach grafu, domyślnie graf jest szary.*

## Skrypty

Wymagają Pythona 3.8+ i niczego poza biblioteką standardową.

| Skrypt | Działanie |
| --- | --- |
| `daily_note.py` | tworzy dzisiejszą notatkę z szablonu w sejfie |
| `vault_lint.py` | sprawdza notatki i rozmiar pamięci agenta |
| `sync_skills.py` | odświeża kopię skilli dla Claude Code |

```bash
python .agents/scripts/daily_note.py
python .agents/scripts/vault_lint.py            # cały sejf
python .agents/scripts/vault_lint.py --changed  # ostatnio zmienione notatki
python .agents/scripts/vault_lint.py --fix      # podgląd zamiany pauz na łączniki
python .agents/scripts/sync_skills.py
```

Linter istnieje też jako osobny program: [sejf-cli](https://github.com/Dawe1600/sejf-cli).

## Testy i CI

```bash
python -m unittest discover -s tests -v
python .agents/scripts/vault_lint.py --path sejf
python .agents/scripts/sync_skills.py --check
```

[CI](.github/workflows/ci.yml) uruchamia te trzy polecenia na Ubuntu i Windowsie przy każdym pushu i pull requeście: testy, lint sejfu i zgodność kopii skilli.

## FAQ

**Czy potrzebuję Pythona?** Nie. Bez niego agent wykonuje te same operacje bezpośrednio na plikach. [Instalacja Pythona](docs/struktura.md#instalacja-pythona).

**Na jakich systemach to działa?** Skrypty są testowane w CI na Ubuntu i Windowsie. CI nie obejmuje macOS, ale skrypty używają tylko biblioteki standardowej Pythona.

**Gdzie są moje dane?** Notatki i pamięć to pliki Markdown na Twoim dysku. Narzędzie agencyjne może jednak wysyłać czytane treści do dostawcy modelu, więc sprawdź jego zasady.

**Ile to kosztuje?** Sejfmate jest bezpłatny. Koszt narzędzia i modelu zależy od tego, co wybierzesz.

## Dokumentacja

- [Linter](docs/linter.md): reguły, flagi, kody wyjścia i wyjątki
- [Pamięć agenta](docs/pamiec.md): pliki, hook, limit rozmiaru, Windows i starsze wersje
- [Struktura katalogów](docs/struktura.md): foldery, skille, skrypty i preset dla zespołów
- [Synchronizacja przez Git](sejf/Baza%20Wiedzy/Synchronizacja%20Sejfu%20%28Git%20-%20PC%20i%20Telefon%29.md): komputery i telefon

## Licencja

[MIT](LICENSE)

Projekt nazywał się wcześniej `obsidian-ai-starter`.
