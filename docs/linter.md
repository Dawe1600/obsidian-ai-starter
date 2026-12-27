# Linter sejfu

`vault_lint.py` sprawdza notatki w `sejf/` i rozmiar pamięci agenta. Używa tylko biblioteki standardowej Pythona. Bez opcji zapisu niczego nie zmienia.

```bash
python .agents/scripts/vault_lint.py
```

## Reguły

| Nazwa | Co zgłasza |
| --- | --- |
| `sensitive_data` | numery PESEL i polskie numery kont z poprawną sumą kontrolną; raport pokazuje tylko końcówkę |
| `pulpit_backlink` | link do Pulpitu z innej notatki |
| `dead_link` | wikilink do nieistniejącego pliku; przy literówce raport podpowiada podobną nazwę |
| `orphan_note` | notatka bez żadnych powiązań z innymi notatkami |
| `missing_tag` | brak tagu w treści lub w polu `tags` YAML; dotyczy folderów `Projekty` i `Baza Wiedzy` |
| `empty_file` | pusta notatka |
| `mermaid_label` | nawias w etykiecie krawędzi Mermaid bez cudzysłowu: `\|tekst (info)\|` zamiast `\|"tekst (info)"\|` |
| `forbidden_dash` | pauza (U+2014) lub półpauza (U+2013) poza kodem |
| `missing_daily` | brak dzisiejszej notatki, jeśli w `Daily Notes/` są już jakieś notatki dzienne |
| `memory_too_large` | `.agents/MEMORY.md` większy niż 9 KB ([dlaczego](pamiec.md#limit-9-kb)) |
| `read_error` | pliku nie da się odczytać lub nie jest w UTF-8 |

Linter pomija foldery `.obsidian`, `.trash` i `.git`.

## Flagi

| Flaga | Działanie |
| --- | --- |
| `--changed` | tylko notatki niezacommitowane i z commitów z ostatnich 24 godzin; wymaga Gita |
| `--files PLIK ...` | tylko wskazane notatki, bez reguł `missing_daily` i `memory_too_large` |
| `--ignore WZORZEC` | pomija notatki o pasującej ścieżce; flagę można powtórzyć |
| `--json` | wynik w formacie JSON |
| `--fix` | podgląd zamiany pauz na łączniki, bez zapisu |
| `--fix --write` | zapis tych zamian |
| `--path KATALOG` | katalog sejfu; domyślnie wykrywany |

`--fix` naprawia tylko pauzy. Nie rusza ich w kodzie, linkach i adresach ani na początku linii. Nie łączy się z `--json`.

## Kody wyjścia

| Kod | Znaczenie |
| --- | --- |
| 0 | brak uwag; także każde udane użycie `--fix` |
| 1 | są uwagi |
| 2 | błąd, na przykład zła flaga, brak pliku lub błąd Gita |

## Wyjątki

Stałe wyjątki wpisz w `.agents/sejf-wyjatki.txt`. W każdej linii podaj nazwę reguły (`*` oznacza wszystkie) i wzorzec ścieżki względem sejfu:

```text
# komentarz
orphan_note  Baza Wiedzy/Kursy/*
```

We wzorcu `*` obejmuje też podfoldery, `?` zastępuje jeden znak, a wielkość liter nie ma znaczenia. Wyjątki nie działają na `missing_daily` i `memory_too_large`, bo te reguły nie dotyczą pojedynczych notatek.

## Zgodność z sejf-cli

[sejf-cli](https://github.com/Dawe1600/sejf-cli) to osobny program z tym samym linterem: poleceniem `sejf lint`. Reguły, opcje i raport są takie same, ale trzeba go zbudować ze źródeł. `vault_lint.py` wymaga tylko Pythona.

Jedna różnica jest celowa: `vault_lint.py` nie zgłasza braku dzisiejszej notatki, dopóki w sejfie nie ma żadnej notatki dziennej.
