# Struktura katalogów

```text
sejfmate/
├── .agents/                        # warstwa agenta
│   ├── AGENTS.md                   # reguły pracy: jedyne źródło
│   ├── SOUL.md                     # charakter i ton asystenta
│   ├── MEMORY.md                   # pamięć: krótki indeks
│   ├── memory/                     # pamięć: pliki tematyczne
│   ├── sejf-wyjatki.txt            # stałe wyjątki lintera
│   ├── setup-preset.example.md     # przykład presetu dla zespołów
│   ├── scripts/                    # skrypty w Pythonie
│   └── skills/                     # skille: źródło
├── .claude/
│   ├── settings.json               # hook wczytujący pamięć
│   └── skills/                     # kopia .agents/skills/ dla Claude Code
├── .github/workflows/ci.yml        # testy i lint w CI
├── sejf/                           # sejf Obsidian
│   ├── .obsidian/                  # ustawienia załączników i notatek dziennych
│   ├── Pulpit.md                   # punkt wejścia
│   ├── Zadania/                    # listy zadań
│   ├── Projekty/                   # notatki projektowe
│   ├── Baza Wiedzy/                # procedury, szablony, poradnik synchronizacji
│   ├── Spotkania/                  # nagrania, transkrypcje i podsumowania
│   ├── Daily Notes/                # notatki dzienne
│   └── _zasoby/                    # obrazy i inne załączniki
├── assets/                         # grafiki README
├── docs/                           # dokumentacja
├── tests/                          # testy
├── AGENTS.md, CLAUDE.md            # odsyłają narzędzia do .agents/AGENTS.md
└── .gitignore                      # pomija m.in. sekrety, nagrania i cache
```

To układ początkowy: podczas konfiguracji agent dopasowuje foldery w `sejf/` do Twoich odpowiedzi i usuwa `assets/`. Folderu `assets/` nie ma też w paczkach ZIP z GitHuba, więc README z takiej paczki nie pokazuje obrazów.

`.gitignore` pomija między innymi `.env`, klucze, nagrania audio, archiwa, pliki PDF i sesję Obsidiana. Takie pliki zostają tylko na dysku i nie synchronizują się przez Git.

## Skille

| Skill | Zadanie |
| --- | --- |
| `setup` | konfiguracja przy pierwszym uruchomieniu i na żądanie, na przykład `/setup` |
| `obsidian-manager` | standardy formatowania i linkowania notatek |
| `grilling` | krótki wywiad z rekomendacjami, gdy brakuje danych lub decyzji |
| `meeting-processor` | transkrypcje i podsumowania nagrań oraz notatek ze spotkań |
| `vault-lint` | audyt sejfu i naprawa po Twojej zgodzie |

`meeting-processor` przyjmuje pliki `.m4a`, `.mp3` i `.wav`. Model musi umieć odczytywać audio, a do podziału nagrań dłuższych niż 20 minut lub większych niż 18 MB potrzebny jest `ffmpeg`. Podsumowanie zawiera diagram Mermaid i tabelę zadań, a Twoje zadania agent dopisuje do listy w sejfie.

Skille edytuj w `.agents/skills/`. Claude Code szuka ich w `.claude/skills/`, dlatego po zmianie odśwież kopię skryptem `sync_skills.py`.

## Skrypty

Skrypty są w `.agents/scripts/` i nie wymagają instalowania pakietów. Jeśli polecenie `python` nie działa w Twoim systemie, użyj `python3`.

- **`daily_note.py`** tworzy notatkę `sejf/Daily Notes/RRRR-MM-DD.md` z szablonu `sejf/Baza Wiedzy/Szablony/Szablon Notatki Dziennej.md`. Folder, format nazwy i szablon bierze z ustawień notatek dziennych Obsidiana. Obsługuje zmienne `{{date}}`, `{{date:FORMAT}}`, `{{time}}`, `{{time:FORMAT}}` i `{{title}}`. Istniejącej notatki nie nadpisuje.
- **`vault_lint.py`** sprawdza sejf: [opis lintera](linter.md).
- **`sync_skills.py`** kopiuje skille do `.claude/skills/`. `--check` tylko porównuje i zwraca kod 1 przy różnicach, a `--prune` usuwa z kopii skille, których nie ma w źródle.

### Instalacja Pythona

Python jest opcjonalny. Bez niego poproś agenta na przykład: „Wygeneruj moją notatkę na dziś”.

- Windows (PowerShell): `winget install Python.Python.3.12`
- macOS (Homebrew): `brew install python`
- Linux (Debian, Ubuntu): `sudo apt install python3`

## Preset dla zespołów

W forku zespołowym możesz z góry ustalić strukturę folderów i wspólne fakty. Skopiuj `.agents/setup-preset.example.md` jako `.agents/setup-preset.md` i dopasuj treść. Skill `setup` zbuduje wtedy podaną strukturę, a zapyta tylko o rolę, ton asystenta, narzędzia i styl odpowiedzi.
