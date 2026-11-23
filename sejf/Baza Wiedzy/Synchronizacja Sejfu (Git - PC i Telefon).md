# 🔄 Synchronizacja Sejfu między Urządzeniami (Git - PC i Telefon)

> [!NOTE] Cel Procedury
> Kompletny poradnik, jak darmowo i bezpiecznie synchronizować swój sejf między kilkoma komputerami (np. Dom / Praca / Laptop) oraz telefonem (iOS / Android) przy użyciu prywatnego repozytorium GitHub i wtyczki **Obsidian Git** (zero opłat abonamentowych, 100% kontroli nad danymi).

---

## 💻 Część 1: Synchronizacja między Komputerami (PC / Mac / Linux)

### Krok 1: Utworzenie prywatnego repozytorium na GitHubie
1. Utwórz nowe, **prywatne (Private)** repozytorium na swoim koncie GitHub (np. `second-brain`).
2. W głównym folderze swojego sejfu (tym zawierającym `.agents/` oraz `sejf/`) podepnij swoje prywatne repozytorium i wypchnij pliki:
   ```bash
   git remote set-url origin https://github.com/TWOJ-LOGIN/TWOJE-REPO.git
   git push -u origin main
   ```

> [!TIP] Ochrona przed ciężkimi plikami i sekretami (`.gitignore`)
> Dołączony w katalogu głównym plik `.gitignore` automatycznie wyklucza pliki tymczasowe Obsidiana (`workspace.json`), klucze i hasła (`.env`, `*.pem`, `*.key`) oraz ciężkie nagrania audio (`*.m4a`, `*.mp3`, `*.wav`), dzięki czemu Twoje repozytorium pozostaje lekkie i bezpieczne.

### Krok 2: Konfiguracja wtyczki Obsidian Git
1. W programie Obsidian wejdź w `Ustawienia -> Wtyczki społeczności (Community plugins)`, zainstaluj i włącz **Obsidian Git**.
2. Sprawdzone ustawienia gwarantujące bezobsługową synchronizację w tle:
   * **Zakładka `Automatic`:**
     * `Use separate commit and push intervals`: **OFF** (push leci od razu po commicie).
     * `Auto commit interval (minutes)`: `10` (automatyczny zapis co 10 minut).
     * `Auto commit after stopping file edits`: **ON** (zapis i push po zakończeniu edycji notatki).
   * **Zakładka `Commit`:**
     * `Stage all changes when nothing is staged`: **ON**.
     * `Commit message on auto commit`: `vault backup: {{date}}`.
   * **Zakładka `Sync`:**
     * `Pull on startup`: **ON** (automatyczne pobranie najnowszych notatek przy starcie Obsidiana).
     * `Push on commit-and-sync`: **ON**.
     * `Pull on commit-and-sync`: **ON**.
   * **Zakładka `Advanced`:**
     * Jeśli w Obsidianie otwierasz sam podfolder `sejf/` (a katalog `.git` jest poziom wyżej), włącz opcję **`Limit file operations to the vault: ON`**, aby wtyczka nie zgłaszała błędu ścieżek spoza sejfu.

### Krok 3: Bezpieczne zamykanie Obsidiana ze skrótem Sync
Zamknięcie okna krzyżykiem `[X]` lub `Alt + F4` potrafi przerwać trwający w tle `git push`.
* Wejdź w `Ustawienia -> Skróty klawiszowe (Hotkeys)`.
* Wyszukaj komendę: **`Git: Commit-and-sync and then close Obsidian`**.
* Przypisz pod nią wygodny skrót (np. `Ctrl + Q`). Przed wyjściem od komputera wciskasz skrót: Obsidian wypycha zmiany do GitHuba i sam bezpiecznie się zamyka.

---

## 📱 Część 2: Synchronizacja na Telefonie (iOS / Android)

> [!IMPORTANT] Złota zasada na iOS: Nie łącz iCloud Drive z Gitem
> Tworząc sejf w aplikacji Obsidian na iPhone, wybierz **"On my iPhone"** (lokalnie w pamięci urządzenia), a **nie** iCloud Drive. Równoczesna synchronizacja tych samych plików przez iCloud i Git powoduje konflikty oraz duplikowanie notatek.

### Metoda A: Wtyczka Obsidian Git (bezpośrednio w aplikacji Obsidian)
1. Wygeneruj na GitHubie token dostępowy: `Settings -> Developer Settings -> Personal access tokens` z uprawnieniem `repo` do Twojego prywatnego repozytorium.
2. Zainstaluj **Obsidian** na telefonie i utwórz pusty, lokalny sejf.
3. Zainstaluj i włącz wtyczkę **Obsidian Git**.
4. Wywołaj z palety poleceń (przesunięcie palcem w dół): `Obsidian Git: Clone an existing remote repo`.
5. Podaj adres HTTPS swojego prywatnego repozytorium, swój login GitHub oraz wygenerowany token PAT jako hasło.
6. Włącz `Pull on startup: ON` oraz przypisz komendę `Git: Commit-and-sync` pod szybki gest mobilny (`Settings -> Mobile -> Quick action`).

### Metoda B: Natywny klient Git (Working Copy na iOS / MGit na Androidzie)
* Na iOS aplikacja **Working Copy** pozwala sklonować repozytorium i udostępnić jego folder bezpośrednio do aplikacji Pliki (*Files*), skąd otwierasz go w Obsidianie (`Open folder as vault`).
* *Wskazówka dla studentów:* Pełna wersja Pro aplikacji Working Copy jest dostępna za darmo w ramach pakietu **GitHub Student Developer Pack**.
* Za pomocą systemowej aplikacji **Skróty (Apple Shortcuts)** możesz skonfigurować automatyczny `Pull` przy otwarciu Obsidiana oraz `Commit + Push` przy jego zamknięciu.

---

## 🔗 Powiązania
* Korzystanie z bazy wiedzy: [[Baza Wiedzy/Jak korzystać z bazy wiedzy|Jak korzystać z bazy wiedzy]]
* Szablon dnia: [[Baza Wiedzy/Szablony/Szablon Notatki Dziennej|Szablon Notatki Dziennej]]
* Zadania: [[Zadania/Zadania|Centralna Lista Zadań]]

---
#wiedza #instrukcja #procedura #obsidian #git #synchronizacja
