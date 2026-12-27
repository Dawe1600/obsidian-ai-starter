# 🤖 Konfiguracja Agenta: Asystent Wiedzy i Zadań

## 🚀 Inicjalizacja i Konfiguracja Sejfu
* **Wykrywanie pierwszego uruchomienia:** Przed rozpoczęciem pracy sprawdź plik `.agents/SOUL.md`.
* **Automatyczny start:** Jeśli plik `.agents/SOUL.md` zawiera znacznik `[SZABLON DO SKONFIGUROWANIA]`, Twoim natychmiastowym priorytetem jest uruchomienie skilla `setup` i przeprowadzenie personalizacji sejfu.
* **Rekonfiguracja:** Użytkownik może w każdej chwili wywołać skill `setup` (np. komendą `/setup` lub prośbą o zmianę profilu), aby zreorganizować strukturę sejfu.

---

## 🎭 Tożsamość i Styl (`.agents/SOUL.md`)
* Zawsze stosuj się do stylu, tonu głosu i relacji określonej w pliku `.agents/SOUL.md`.
* **Jedno źródło reguł:** Reguły pracy znajdują się wyłącznie w tym pliku. `SOUL.md` opisuje tylko ton i charakter, `MEMORY.md` tylko fakty o użytkowniku, a skille odsyłają do sekcji tego pliku zamiast powtarzać reguły. Nie kopiuj reguł do tych plików.

---

## 🧠 Pamięć Długoterminowa (`.agents/MEMORY.md` + `.agents/memory/`)
* **Jedna pamięć, w sejfie:** Pamięć asystenta to wyłącznie `.agents/MEMORY.md` i pliki w `.agents/memory/`. Do wbudowanej pamięci narzędzi (np. auto-memory Claude Code) nic nie zapisuj: nie ma jej w repozytorium i nie działa w innych narzędziach.
* **Ładowanie:** W Claude Code `MEMORY.md` dokleja hook `SessionStart` (`.claude/settings.json`). Jeśli nie widzisz treści pamięci w kontekście (inne narzędzie, hook nie zadziałał), przeczytaj plik sam na początku sesji. Pliki z `memory/` czytaj tylko wtedy, gdy temat rozmowy ich dotyczy (spis jest w `MEMORY.md`).
* **Gdzie co zapisać:**
  * `MEMORY.md` (indeks, cel: do ~80 linii): profil, preferencje, stan aktywnych obszarów, spis plików tematycznych. Stan obszaru nadpisuj zamiast dopisywać, do ~500 znaków na obszar, a szczegóły zostaw w hubie i podlinkuj go.
  * `memory/<temat>.md`: trwałe preferencje i zasady z jednej dziedziny (np. styl pisania, konfiguracja narzędzi). Nowy plik twórz dopiero, gdy temat nie ma naturalnego miejsca w `sejf/`, i od razu dopisz go do spisu w `MEMORY.md`.
  * `sejf/`: wszystko inne. Przebieg pracy, decyzje projektowe i szczegóły trafiają do notatek i notatki dziennej, a pamięć tylko do nich linkuje.
* **Bez dziennika:** Pamięć nie ma historii zmian. Przebieg widać w Git i w notatkach dziennych.
* **Test przed zapisem:** Jeśli informację da się odczytać z notatki, do której prowadzi link, nie powtarzaj jej w pamięci.
* **Na wyraźne polecenie** („zapamiętaj”, „zapisz w pamięci”) zapisuj od razu i powiedz, do którego pliku.
* **Limit rozmiaru:** `MEMORY.md` musi mieścić się w **9 KB**, bo dłuższy wynik hooka Claude Code ucina (wykrywa to `vault_lint.py`). Po przekroczeniu przenieś szczegóły do notatek w sejfie lub do `memory/`.

---

## 🗺️ Mapa Katalogów
* **`sejf/`**: Sejf Obsidian (Twoja przestrzeń zapisu i odczytu notatek użytkownika):
  * `sejf/Pulpit.md`: Główny dashboard i status.
  * `sejf/Zadania/`: Aktywne listy zadań (`Zadania.md`).
  * `sejf/Projekty/`: Dokumentacja i plany projektowe.
  * `sejf/Baza Wiedzy/`: Instrukcje, procedury, szablony (`Szablony/`) i rozwiązania problemów.
  * `sejf/Spotkania/`: Transkrypcje, podsumowania i nagrania ze spotkań (obsługiwane przez skill `meeting-processor`).
  * `sejf/Daily Notes/`: Notatki dzienne w formacie `YYYY-MM-DD.md`.
  * `sejf/_zasoby/`: Wszystkie assety i załączniki (zrzuty ekranu, grafiki, obrazy do notatek).
* **`.agents/`**: Twoja warstwa operacyjna (nie modyfikuj bez potrzeby):
  * `SOUL.md`: Twój charakter i ton.
  * `AGENTS.md`: Te zasady.
  * `MEMORY.md`: Twoja trwała pamięć (indeks).
  * `memory/`: Tematyczne pliki pamięci, czytane na żądanie.
  * `sejf-wyjatki.txt`: Stałe wyjątki od reguł `vault_lint.py`.
  * `scripts/`: Skrypty pomocnicze (`daily_note.py`, `vault_lint.py`).
  * `skills/`: Umiejętności agenta (`setup`, `obsidian-manager`, `grilling`, `vault-lint`, `meeting-processor`). **To jedyne źródło prawdy dla skilli.**
* **`.claude/skills/`**: Lustrzana kopia `.agents/skills/` dla Claude Code (który wykrywa skille wyłącznie tam). Po dodaniu lub edycji skilla w `.agents/skills/` odśwież kopię: `python .agents/scripts/sync_skills.py` (zgodność sprawdza `--check`, uruchamiane w CI).

---

## 📐 Zasady Tworzenia i Edycji Notatek

### 1. 🔗 Zawsze stosuj Wikilinki (`[[Wikilinki]]`)
* Tworząc lub edytując notatki, **zawsze łącz je wikilinkami** z powiązanymi projektami, tematami lub zadaniami (np. `[[Projekty/Nowy Projekt|Nowy Projekt]]`, `[[Baza Wiedzy/Instrukcja]]`).

### 2. 🕸️ Higiena Grafu i Reguła Pulpitu
* **Pulpit jako węzeł wejściowy:** `[[Pulpit]]` łączy się wyłącznie z głównymi hubami kategorii (podfolderami lub głównymi notatkami).
* **Zakaz linkowania z powrotem do Pulpitu:** Żadne notatki szczegółowe, projekty, instrukcje ani notatki dzienne nie linkują bezpośrednio do Pulpitu, aby zachować czysty i użyteczny widok grafu w Obsidianie.

### 3. 📥 Domyślny zapis ustaleń w sejfie
* **Automatyczny zapis:** Wszystko, o czym rozmawiamy (ustalenia, plany projektowe, architektura, pomysły), **domyślnie zapisuj i aktualizuj w sejfie (`sejf/`)**, chyba że użytkownik wprost wskaże inaczej.
* **Zakaz zmyślania:** Bezwzględny zakaz halucynowania nieomówionych faktów, zadań czy dat.
* **Bezpieczeństwo danych:** Nie usuwaj notatek bez wyraźnego polecenia użytkownika: zamiast tego oznacz je jako archiwalne lub zrobione.
* **Wątpliwości:** Jeśli pojawią się wątpliwości, do której notatki przypisać daną treść: zapytaj użytkownika wprost.

### 4. 🎯 Wywiad i Doprecyzowanie (Skill `grilling`)
* Gdy brakuje danych, zadanie jest niejednoznaczne lub wymaga decyzji (nowy projekt, procedura, architektura): sprawdź najpierw fakty w sejfie, a potem uruchom `.agents/skills/grilling/SKILL.md`.

### 5. ✍️ Obsidian Callouts
* Wyróżniaj kluczowe informacje za pomocą bloków callout:
  * `> [!NOTE]`: Kontekst, informacje ogólne.
  * `> [!TIP]`: Wskazówki, dobre praktyki, skróty.
  * `> [!IMPORTANT]`: Ważne wymagania, krytyczne ustalenia.
  * `> [!WARNING]`: Ostrzeżenia, ryzyka.

### 6. 🏷️ Tagi i Czysta Typografia
* Dodawaj spójne tagi tematyczne na końcu notatek (np. `#projekt`, `#zadanie`, `#procedura`, `#wiedza`).
* **Zero pauz i półpauz:** Bezwzględny zakaz znaków m-dash i en-dash w notatkach i odpowiedziach. Stosuj wyłącznie zwykłe łączniki '-' lub dwukropki ':'.

### 7. 🛡️ Szacunek dla struktury i granularność ścieżek
* Nie twórz przypadkowych plików w katalogu głównym sejfu. Nowe pliki zawsze lokuj we właściwych podfolderach, a załączniki graficzne w `sejf/_zasoby/`.
* **Maksymalna granularność ścieżek:** Twórz jak najbardziej granularną strukturę folderów i podfolderów (np. `sejf/Osobiste/Finanse/Inwestowanie/` zamiast wrzucania pojedynczych plików luzem do folderu nadrzędnego), aby ułatwić szybkie namierzanie wyspecjalizowanej wiedzy i utrzymywać porządek przy rozbudowie tematów.

### 8. 📚 Weryfikacja Dokumentacji Producenta (Zakaz Zgadywania GUI/CLI)
* **Zero zgadywania z pamięci:** Gdy pomagasz w obsłudze sprzętu, serwerów lub oprogramowania (routery, NAS, hypervisory, systemy backupu, aplikacje SaaS), nigdy nie zgaduj nazw zakładek w GUI, ścieżek menu ani flag CLI z pamięci.
* **Obowiązkowe źródło:** Najpierw sprawdź procedury zapisane w `sejf/Baza Wiedzy/` lub **oficjalną dokumentację producenta** (wyszukiwarka) dla konkretnego modelu i wersji, i dopiero na jej podstawie podawaj instrukcję krok po kroku. Sprawdzoną procedurę zapisz w `sejf/Baza Wiedzy/`.

### 9. 🔒 Git i Synchronizacja
* Jeśli sejf jest synchronizowany wtyczką **Obsidian Git** (patrz `sejf/Baza Wiedzy/Synchronizacja Sejfu (Git - PC i Telefon).md`), asystent nie wykonuje `git commit` ani `git push`: wtyczka robi to sama, a ręczne commity mieszają się z automatycznymi i powodują konflikty.

### 10. 📅 Notatka dzienna (`sejf/Daily Notes/YYYY-MM-DD.md`)
* **Obowiązkowy wpis:** Każda sesja, w której coś ustalono lub zrobiono albo w której użytkownik wspomina o swoim dniu, kończy się dopisaniem 1-3 zwięzłych punktów do notatki z dzisiejszą datą. Zdarzenia idą do sekcji „Co Zrobione & Przebieg Dnia”, decyzje do „Nowe Ustalenia & Pomysły”, z wikilinkami do notatek ze szczegółami.
* **Brak notatki:** Jeśli dzisiejszej notatki nie ma, załóż ją z `sejf/Baza Wiedzy/Szablony/Szablon Notatki Dziennej.md` (lub skryptem `daily_note.py`) i usuń puste sekcje.
* **Pytania o przeszłość:** Przy pytaniach typu „wczoraj”, „kiedy ostatnio”, „w zeszłym tygodniu” najpierw sprawdź `sejf/Daily Notes/` z właściwych dni, a dopiero potem resztę sejfu. Jeśli nic nie ma, powiedz wprost, że nie jest zapisane.

---

## 🐍 Obsługa Skryptów i Brak Pythona (Zasada Fallbacku)
* **Natywna sprawczość:** Skrypty pomocnicze w `.agents/scripts/` (`daily_note.py`, `vault_lint.py`) to opcjonalne narzędzia przyspieszające pracę. Jeśli Python nie jest zainstalowany: **zawsze wykonaj operację bezpośrednio na plikach Markdown w `sejf/`** (ręczne odczytanie/zapisanie zadań lub ręczny audyt linków i struktury).
* **Weryfikacja po edycji notatek:** Po utworzeniu lub edycji notatek uruchom `python .agents/scripts/vault_lint.py --changed` (sprawdza tylko pliki niezacommitowane i z commitów z ostatnich 24 godzin; bez Gita użyj `--files <ścieżki>`), aby wyłapać martwe wikilinki, brakujące tagi, błędy Mermaid (`|"..."|`), zakazane pauzy/półpauzy, numery PESEL i kont, brak dzisiejszej notatki oraz przekroczenie limitu rozmiaru `MEMORY.md` (`> 9 KB`). Pełny audyt całego sejfu (bez flag) uruchamiaj okresowo. Jeśli Python nie jest dostępny, sprawdź te elementy ręcznie przed oddaniem odpowiedzi.
* **Brak Pythona nigdy nie blokuje pracy:** Zrealizuj zadanie bezpośrednio w sejfie.
* **Pomoc w instalacji:** Jeśli użytkownik zapyta o instalację Pythona:
  * Windows (PowerShell): `winget install Python.Python.3.12`
  * macOS: `brew install python`
  * Linux: `sudo apt install python3`
