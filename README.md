# 🧠 Obsidian + AI Agent Starter Pack

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Obsidian](https://img.shields.io/badge/Obsidian-v1.0+-7C3AED.svg?logo=obsidian&logoColor=white)](https://obsidian.md)
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB.svg?logo=python&logoColor=white)](https://python.org)
[![Architektura](https://img.shields.io/badge/Architektura-Zero_Lock--in-orange.svg)]()

![Obsidian AI Agent Banner](assets/banner.svg)

> Gotowy, modularny szablon łączący Twój lokalny sejf notatek **Obsidian** z autonomicznym **Agentem AI** (np. Antigravity, Claude Code, Cursor, Windsurf) i dowolnym wybranym modelem.
>
> ✅ Przetestowane w **Antigravity** (Gemini Flash 3.8) i **OpenCode** (MiMo-V2.6-Flash Free). Szczegóły: [Przetestowane ścieżki](#-przetestowane-ścieżki).

---

## 📸 Podgląd w Działaniu

### 1. Centrum Dowodzenia i Współpraca z Agentem AI
Twój sejf posiada uporządkowany Pulpit wejściowy, a asystent AI na bieżąco odczytuje zadania, aktualizuje projekty, przetwarza nagrania ze spotkań i rejestruje nową wiedzę w czystym formacie Markdown:

![Podgląd Pulpitu i Agenta](assets/dashboard-preview.svg)

### 2. Czysty Graf Powiązań (Higiena Grafu Wiedzy)
Koniec z chaotycznymi pajęczynami, w których każda notatka linkuje bezsensownie do strony głównej. Zastosowano ścisłą regułę hierarchii: `Pulpit` łączy się wyłącznie z hubami kategorii, a notatki szczegółowe łączą się horyzontalnie między sobą:

![Podgląd Grafu Obsidian](assets/graph-preview.svg)

---

## 🏗️ Architektura: Separacja Logiki od Danych (Separation of Concerns)

Większość poradników uczy wrzucania plików konfiguracyjnych bezpośrednio do sejfu notatek. W tym szablonie zastosowano czystą architekturę inżynierską:

```text
WORKSPACE/
├── .agents/                      <-- 🤖 Warstwa operacyjna (Mózg Agenta)
│   ├── SOUL.md                   # Tożsamość, charakter i styl asystenta
│   ├── AGENTS.md                 # Kodeks i zasady postępowania agenta
│   ├── MEMORY.md                 # Aktywna pamięć długoterminowa asystenta
│   ├── MEMORY_ARCHIVE.md         # Archiwum historycznych zmian pamięci (higiena kontekstu)
│   ├── scripts/                  # Automatyzacje i skrypty w Pythonie (zero zewnętrznych zależności)
│   │   ├── daily_note.py         # Generator notatki dziennej z szablonu w sejfie
│   │   ├── vault_lint.py         # Linter higieny grafu, wikilinków, Mermaid, typografii i rozmiaru pamięci
│   │   └── sync_skills.py        # Kopia skilli do .claude/skills/ (Claude Code)
│   └── skills/                   # Specjalistyczne umiejętności agenta
│       ├── setup/                # Kreator pierwszego uruchomienia i rekonfiguracji
│       ├── obsidian-manager/     # Standardy formatowania, higiena grafu i wikilinki
│       ├── grilling/             # Uniwersalny wywiad decyzyjny z rekomendacjami
│       ├── meeting-processor/    # Transkrypcje i podsumowania nagrań ze spotkań/wykładów
│       └── vault-lint/           # Narzędzie audytu i naprawy spójności sejfu
│
├── .claude/skills/               <-- 🪞 Lustrzana kopia .agents/skills/ dla Claude Code
├── AGENTS.md                     # Punkt wejścia dla agentów (wskazuje .agents/AGENTS.md)
├── CLAUDE.md                     # Import @AGENTS.md dla Claude Code / Claude Desktop
│
├── sejf/                         <-- 📓 Czysty Sejf Obsidian (Twoje Dane)
│   ├── .obsidian/                # Prekonfigurowane ustawienia (załączniki, Daily Notes)
│   ├── Pulpit.md                 # Główny dashboard i centrum dowodzenia
│   ├── Zadania/                  # Aktywne listy zadań i checklisty
│   ├── Projekty/                 # Notatki projektowe
│   ├── Baza Wiedzy/              # Procedury, szablony i poradnik synchronizacji Git (PC + Mobile)
│   ├── Spotkania/                # Podsumowania, transkrypcje i nagrania audio
│   ├── Daily Notes/              # Notatki dzienne
│   └── _zasoby/                  # Dedykowany folder na wszystkie zrzuty ekranu i obrazy
│
├── assets/                       # Grafiki demonstracyjne README (usuwane automatycznie po setupie)
├── .gitignore                    # Ochrona przed wyciekiem sekretów (.env), cache i ciężkich plików audio
└── README.md
```

### Przepływ Informacji w Systemie

```mermaid
flowchart TD
    subgraph AgentWorkspace["🤖 Warstwa Agenta (.agents/)"]
        direction TB
        Soul["🎭 SOUL.md<br/>Tożsamość, ton i styl"]
        Agents["📜 AGENTS.md<br/>Reguły i procedury"]
        Memory["🧠 MEMORY.md + ARCHIVE<br/>Pamięć trwała z rotacją"]
        Tools["🛠️ scripts/ & skills/<br/>daily_note, vault_lint, meeting-processor"]
    end

    subgraph Narzedzie["⚡ Środowisko Agencyjne (Antigravity / Claude Code / Cursor / Windsurf)"]
        direction TB
        Prompt["Czat z użytkownikiem & Wykonywanie zadań"]
    end

    subgraph ObsidianVault["📓 Sejf Obsidian (sejf/)"]
        direction TB
        Pulpit["🎯 Pulpit.md<br/>Jedyny Punkt Wejścia"]
        subgraph Huby["Huby Kategorii"]
            direction LR
            Zadania["📝 Zadania/"]
            Projekty["🚀 Projekty/"]
            Wiedza["📚 Baza Wiedzy/"]
            Spotkania["🎙️ Spotkania/"]
            Daily["📅 Daily Notes/"]
        end
    end

    Prompt <-->|"1. Odczyt tożsamości i pamięci"| AgentWorkspace
    Prompt <-->|"2. Odczyt i automatyczny zapis notatek"| ObsidianVault
    Pulpit -->|"Nawigacja hubów (brak pętli zwrotnych)"| Huby
```

### Dlaczego taki podział?
1. **Czystość w Obsidianie:** W aplikacji Obsidian otwierasz podfolder `sejf/`. Twój graf powiązań i drzewo plików są wolne od technicznych skryptów, logów i reguł, a wszystkie grafiki i zrzuty ekranu lądują automatycznie w `sejf/_zasoby/`.
2. **Higiena grafu wiedzy i walidacja Mermaid:** Zastosowano regułę czystego grafu (`Pulpit` łączy się wyłącznie z hubami kategorii), a wbudowany linter `vault_lint.py` pilnuje poprawnych wikilinków, tagów, cytowania nawiasów w diagramach Mermaid (`|"..."|`) oraz czystej typografii (brak pauz `—`/`–`).
3. **Przetwarzanie nagrań audio (`meeting-processor`):** Wrzuć nagranie ze spotkania, szkolenia lub wykładu (`.m4a`, `.mp3`, `.wav`), a agent wygeneruje ustrukturyzowaną transkrypcję, podsumowanie z diagramem Mermaid i tabelą zadań (Action Items) oraz automatycznie dopisze zadania do Twojej listy.
4. **Higiena okna kontekstowego (`MEMORY_ARCHIVE.md`):** Twoja pamięć AI żyje w pliku `MEMORY.md`, a starsze wpisy historyczne są rotowane do `MEMORY_ARCHIVE.md`, dzięki czemu agent zachowuje pełną pamięć bez zapychania kontekstu. Linter pilnuje twardego limitu `40 KB`, aby pamięć zawsze dała się wczytać w całości.
5. **Gotowa synchronizacja PC + Telefon (Zero Lock-in):** W `sejf/Baza Wiedzy/` znajdziesz gotową instrukcję bezpłatnej synchronizacji sejfu między wieloma komputerami i telefonem (iOS / Android) przez prywatne repozytorium GitHub i wtyczkę Obsidian Git, wraz z pancernym `.gitignore` chroniącym przed wrzuceniem kluczy czy ciężkich plików audio.

---

## 🚀 Szybki Start w 3 Krokach

### Krok 1: Pobierz szablon
* **Opcja A (Git):** Sklonuj repozytorium na swój dysk:
  ```bash
  git clone https://github.com/Dawe1600/obsidian-ai-starter.git
  ```
* **Opcja B (Bez Gita: ZIP):** Pobierz najnowszą paczkę z zakładki [Releases](https://github.com/Dawe1600/obsidian-ai-starter/releases) lub kliknij zielony przycisk **`<> Code`** -> **Download ZIP** na samej górze strony i rozpakuj archiwum w wybranym miejscu na dysku.

> [!TIP] Samoczyszczące środowisko
> Nie musisz ręcznie usuwać grafik demonstracyjnych. Po przeprowadzeniu konfiguracji w Kroku 2, asystent AI automatycznie usunie zbędne materiały demonstracyjne (`assets/`), pozostawiając idealnie czysty sejf.

### Krok 2: Otwórz Workspace i Skonfiguruj Asystenta
1. Uruchom swoje narzędzie agencyjne (np. **Antigravity**, **Cursor**, **Claude Code**, **Cline**, **Windsurf** itp.).
2. Jako katalog roboczy (Workspace) otwórz **główny folder projektu** (ten zawierający zarówno `.agents/`, jak i `sejf/`).
3. Wybierz swój preferowany model (np. Claude, Gemini, GPT lub model lokalny).
4. Napisz dowolną pierwszą wiadomość (np. *„Cześć, zacznijmy!”*).
   * Agent automatycznie wykryje pierwsze uruchomienie, uruchomi wbudowany skill `setup`, przeprowadzi krótki wywiad w 3 krokach i sam zbuduje strukturę sejfu oraz skonfiguruje pliki `SOUL.md` i `MEMORY.md`.

> [!NOTE] Claude Code i Claude Desktop
> W katalogu głównym jest plik `CLAUDE.md`, który importuje `AGENTS.md`. Claude wczytuje go automatycznie, więc nie musisz niczego konfigurować. Instrukcja dla osób nietechnicznych: [Claude Desktop krok po kroku](#-claude-desktop-krok-po-kroku-tryb-code).

### Krok 3: Otwórz Sejf w Obsidianie
1. Uruchom program **Obsidian**.
2. Kliknij **Otwórz folder jako sejf** (Open folder as vault).
3. Wskaż podfolder `sejf/` i ciesz się gotowym, spersonalizowanym centrum dowodzenia!

---

## 🧪 Przetestowane ścieżki

Szablon to zwykłe pliki Markdown z zasadami w `AGENTS.md`. Sprawdziliśmy go na tych ścieżkach:

| Narzędzie | Model | Plik startowy |
| --- | --- | --- |
| **Antigravity** | Gemini Flash 3.8 | `AGENTS.md` |
| **OpenCode** | MiMo-V2.6-Flash Free | `AGENTS.md` |

Ścieżka **Claude Desktop (tryb Code)** opisana niżej korzysta z `CLAUDE.md` i czeka na ręczne potwierdzenie. Inne narzędzia (Cursor, Windsurf, Cline) nie były testowane.

---

## 🖥️ Claude Desktop krok po kroku (tryb Code)

Ścieżka dla osób, które nie chcą używać terminala. Claude Desktop ma wbudowany tryb Code (Claude Code w okienku aplikacji), który pracuje bezpośrednio na plikach w wybranym folderze.

> [!WARNING] Nazwy przycisków mogą się różnić
> Interfejs Claude Desktop zmienia się między wersjami, dlatego poniżej opisujemy kroki ogólnie. Jeśli coś wygląda inaczej, sprawdź aktualną dokumentację Claude Code na stronie Anthropic.

1. **Zainstaluj Claude Desktop** z oficjalnej strony Anthropic i zaloguj się na swoje konto Claude.
   <!-- ZRZUT EKRANU: ekran logowania Claude Desktop (do uzupełnienia, plik w assets/) -->
2. **Przełącz aplikację w tryb Code.** Szukaj przełącznika lub zakładki z nazwą „Code” w oknie aplikacji (zwykły czat nie ma dostępu do plików).
   <!-- ZRZUT EKRANU: przełącznik trybu Code (do uzupełnienia, plik w assets/) -->
3. **Wskaż folder sejfu.** Przy rozpoczynaniu nowej sesji aplikacja powinna poprosić o wybór folderu roboczego (lub udostępnić przycisk wyboru folderu). Wybierz **główny folder projektu** (ten, w którym są `CLAUDE.md`, `.agents/` i `sejf/`), a nie sam podfolder `sejf/`.
   <!-- ZRZUT EKRANU: wybór folderu roboczego (do uzupełnienia, plik w assets/) -->
4. **Napisz pierwszą wiadomość** (np. *„Cześć, zacznijmy!”*). Claude wczyta `CLAUDE.md`, a przez niego zasady z `AGENTS.md`, i uruchomi skill `setup`.
   <!-- ZRZUT EKRANU: pierwsza wiadomość i start skilla setup (do uzupełnienia, plik w assets/) -->
5. **Zatwierdzaj zmiany plików.** Przy pierwszych edycjach aplikacja może pytać o zgodę na zapis. To normalne: agent tworzy notatki w `sejf/` i uzupełnia `.agents/SOUL.md` oraz `.agents/MEMORY.md`.
   <!-- ZRZUT EKRANU: prośba o zgodę na edycję pliku (do uzupełnienia, plik w assets/) -->

> [!TIP] Skille w Claude
> Claude szuka skilli w `.claude/skills/`. Ten folder jest kopią `.agents/skills/` i jest już gotowy, więc skille (`setup`, `meeting-processor` itd.) działają od razu.

---

## ⚙️ Wbudowane Skrypty i Narzędzia

W folderze `.agents/scripts/` znajdują się gotowe narzędzia w standardowym Pythonie 3 (zero zewnętrznych instalacji `pip`):
* `daily_note.py`: tworzy notatkę dzienną w `sejf/Daily Notes/YYYY-MM-DD.md` z szablonu `sejf/Baza Wiedzy/Szablony/Szablon Notatki Dziennej.md` (zmienne Obsidian Templates: `{{date}}`, `{{date:FORMAT}}`, `{{time}}`, `{{title}}`).
* `vault_lint.py`: błyskawiczny linter spójności sejfu. Sprawdza higienę grafu (brak linków zwrotnych do Pulpitu), wykrywa martwe wikilinki, osierocone notatki, brakujące tagi, niecytowane nawiasy w etykietach Mermaid, zakazane pauzy oraz przekroczenie limitu rozmiaru `MEMORY.md` (`> 40 KB`). Flagi `--changed` (tylko pliki zmienione wg `git status`) i `--files` (wskazane pliki) pozwalają sprawdzić wyłącznie świeżo edytowane notatki.
* `sync_skills.py`: kopiuje skille z `.agents/skills/` (źródło prawdy) do `.claude/skills/`, gdzie szuka ich Claude Code. Uruchom po dodaniu lub edycji skilla.

Uruchomienie w terminalu:
```bash
# Generator notatki dziennej
python .agents/scripts/daily_note.py

# Audyt higieny całego sejfu
python .agents/scripts/vault_lint.py

# Audyt tylko zmienionych notatek (szybki check po edycji)
python .agents/scripts/vault_lint.py --changed

# Odświeżenie kopii skilli dla Claude Code
python .agents/scripts/sync_skills.py
```

> [!TIP] Brak Pythona na komputerze? Żaden problem!
> Skrypt Pythona to tylko opcjonalne ułatwienie. Twój asystent AI potrafi wykonać dokładnie to samo bezpośrednio w oknie czatu: wystarczy napisać: *„Wygeneruj moją notatkę na dziś”*, a agent utworzy plik sam, bez potrzeby instalowania czegokolwiek.

---

## ❓ Najczęściej Zadawane Pytania (FAQ)

### Czy to działa na Windowsie, macOS i Linuksie?
Tak. Zarówno pliki Markdown w Obsidianie, jak i skrypty w standardowym Pythonie 3 działają w 100% identycznie na każdym systemie operacyjnym.

### Czy muszę płacić za modele AI?
Nie. Możesz korzystać ze środowisk takich jak **Antigravity** na darmowym planie, narzędzi typu **Open Code**, bezpłatnych kluczy API (np. darmowy dostęp do modeli Gemini w Google AI Studio) lub całkowicie darmowych modeli lokalnych uruchomionych na własnym komputerze przez Ollama (np. Llama 3, Qwen).

### Gdzie przechowywane są moje notatki i pamięć agenta?
Wszystkie notatki w sejfie oraz pamięć długoterminowa asystenta (`MEMORY.md`) żyją w 100% na Twoim dysku twardym w otwartym formacie Markdown. Masz pełną kontrolę nad swoimi danymi i zero vendor lock-inu.

### Co jeśli nie mam lub nie znam Pythona?
Nie musisz mieć ani znać Pythona! Twój asystent AI potrafi wykonać wszystkie operacje bezpośrednio na plikach Markdown w oknie czatu. Jeśli jednak chcesz korzystać ze skryptu w tle, możesz zainstalować Pythona w 10 sekund jedną komendą:
* **Windows (PowerShell):** `winget install Python.Python.3.12`
* **macOS:** `brew install python`
* **Linux:** `sudo apt install python3`

---

## 📄 Licencja & Społeczność
Szablon jest całkowicie darmowy (licencja MIT). Możesz go dowolnie modyfikować i dopasowywać pod swój workflow.
