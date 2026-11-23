---
name: meeting-processor
description: Przetwarzanie nagrań audio i notatek ze spotkań, szkoleń lub wykładów na ustrukturyzowane transkrypcje oraz podsumowania w sejfie Obsidian (sejf/Spotkania/). Uruchamiaj ZAWSZE, gdy użytkownik wspomina o nagraniu ze spotkania, pliku audio (.m4a, .mp3, .wav), prosi o transkrypcję, podsumowanie rozmowy, wyciągnięcie zadań (Action Items) ze spotkania lub gdy w sejfie pojawia się nowe nagranie.
---

# 🎙️ Skill: Meeting Processor (Transkrypcje i Podsumowania Spotkań)

Ten skill definiuje deterministyczny, zoptymalizowany pod kątem szybkości i minimalizacji zużycia tokenów proces zamiany nagrań audio ze spotkań, rozmów, szkoleń lub wykładów na czytelną transkrypcję, podsumowanie z diagramem Mermaid oraz automatyczną propagację zadań i wiedzy w sejfie Obsidian (`sejf/`).

---

## 🎯 Główne Założenia i Zasada "Zero Domysłów"

**Zasady kardynalne:**
1. **Natywny odczyt multimodalny:** Jeśli model wspiera natywny odczyt plików audio (`.m4a`, `.mp3`, `.wav`) poprzez narzędzie odczytu plików (`read_file`), użyj go bezpośrednio bez instalowania zewnętrznych bibliotek. Dla bardzo długich nagrań (>60-90 min) możesz podzielić plik bezstratnie za pomocą `ffmpeg -i <plik> -c copy -f segment -segment_format mp4 -segment_time 2700 <wzorzec_%02d.m4a>`.
2. **Ścisła zasada Fail-Fast:** Jeśli plik audio jest pusty, uszkodzony, wyciszony lub nie zawiera mowy: **natychmiast przerwij analizę tego pliku**, odnotuj problem i poinformuj użytkownika. Nie przeszukuj całego dysku w poszukiwaniu innych wersji pliku.
3. **Autonomia nazewnictwa:** Samodzielnie ustal zwięzły temat spotkania `[Temat]` na podstawie kontekstu i nagrania (np. `Planowanie Architektury API` lub `Wykład Sieci Komputerowe`). Nie pytaj o nazwy, jeśli wynikają jednoznacznie z treści.
4. **Czysta typografia:** Bezwzględny zakaz używania znaków pauzy oraz półpauzy (m-dash `—`, en-dash `–`). Stosuj wyłącznie standardowy łącznik `-` lub dwukropek `:`.

---

## 🗺️ Standard Struktury i Nazewnictwa Plików

Domyślna struktura w `sejf/Spotkania/` (lub w podfolderze `Spotkania/` wewnątrz wybranego obszaru, np. `sejf/Praca/Spotkania/`):

```text
sejf/Spotkania/
├── audio/YYYY-MM-DD/           # Pliki nagrań i segmenty (.m4a, .mp3, .wav)
├── podsumowania/YYYY-MM-DD/    # Notatki podsumowujące (Executive Summary, Mermaid, Action Items)
└── transkrypcja/YYYY-MM-DD/    # Uporządkowane zapisy rozmowy z blokami czasowymi
```

> [!NOTE] Ochrona repozytorium przed ciężkimi plikami (`.gitignore`)
> Plik `.gitignore` w katalogu głównym automatycznie ignoruje rozszerzenia audio (`*.mp3`, `*.wav`, `*.m4a`, `*.ogg`, `*.flac`, `*.aac`). Dzięki temu nagrania w `audio/` pozostają wyłącznie lokalnie na dysku i nie obciążają repozytorium Git.

### Standard Nazewnictwa
Ponieważ data znajduje się w nazwie podfolderu (`YYYY-MM-DD/`), w nazwach plików wewnątrz niego **nie powtarzamy daty**:
* **Podsumowanie:** `sejf/Spotkania/podsumowania/YYYY-MM-DD/[Temat] - Podsumowanie.md`
* **Transkrypcja:** `sejf/Spotkania/transkrypcja/YYYY-MM-DD/[Temat] - Transkrypcja.md`
* **Nagranie Audio:** `sejf/Spotkania/audio/YYYY-MM-DD/[Temat] - Audio.m4a` (lub przy wielu częściach: `[Temat] - Czesc 1.m4a`, `[Temat] - Czesc 2.m4a`)

*(Jeśli w danym projekcie użytkownik preferuje płaską strukturę bez podfolderów daty, stosuj prefiks `YYYY-MM-DD [Temat] - Podsumowanie.md`).*

---

## ⚡ Procedura Wykonania Krok po Kroku (Pipeline End-to-End)

### Krok 1: Weryfikacja i Standaryzacja Pliku Audio
1. Zlokalizuj plik audio wskazany przez użytkownika.
2. Przenieś go do odpowiedniego podfolderu `audio/YYYY-MM-DD/` i nadaj czytelny tytuł `[Temat] - Audio.<ext>`.
3. Odczytaj zawartość nagrania (lub przekazanych surowych notatek tekstowych ze spotkania).

---

### Krok 2: Generowanie Transkrypcji (`transkrypcja/YYYY-MM-DD/`)

Wygeneruj plik `[Temat] - Transkrypcja.md` stosując **inteligentną kompresję**:
* Podziel nagranie na bloki tematyczne z sygnaturami czasowymi: `**[MM:SS - MM:SS] Tytuł wątku**`.
* Zapisuj wypowiedzi z prefiksami mówców lub ról: `* **Uczestnik A:** Wypowiedź`, `* **Prowadzący:** Wypowiedź`.
* **Optymalizacja tokenów:** Usuń powtórzenia, zacięcia, puste wtrącenia ("yyy", "eee") oraz luźne dygresje. Zachowaj 100% merytoryki, faktów, liczb, decyzji i ustaleń.

#### Wzorzec Transkrypcji:
```markdown
# 🎙️ Transkrypcja Spotkania: [Temat Spotkania]

> [!NOTE] Metadane Nagrania
> * **Data spotkania:** YYYY-MM-DD
> * **Plik źródłowy audio:** `![[Spotkania/audio/YYYY-MM-DD/[Temat] - Audio.m4a]]`
> * **Czas trwania:** [MM minut SS sekund]
> * **Uczestnicy:** [Imiona / Role]
> * **Notatka główna ze spotkania:** [[Spotkania/podsumowania/YYYY-MM-DD/[Temat] - Podsumowanie|[Temat] - Podsumowanie]]

---

## ⏱️ Pełny Zapis Przebiegu Rozmowy

**[00:00 - 02:15] Wprowadzenie i cel rozmowy**
* **Rozmówca:** [Treść merytoryczna wypowiedzi]
* **Użytkownik:** [Treść merytoryczna wypowiedzi]
```

---

### Krok 3: Generowanie Podsumowania (`podsumowania/YYYY-MM-DD/`)

Wygeneruj plik `[Temat] - Podsumowanie.md` według wzorcowej struktury:
1. **Tytuł z ikoną:** `# 🤝 Spotkanie: [Temat]`
2. **Callout Metadanych `[!NOTE]`:** Data, Uczestnicy, Obszar/Projekt, Status, Powiązane tematy (wikilinki), Nagranie audio, Pełny zapis rozmowy (`[[Spotkania/transkrypcja/YYYY-MM-DD/[Temat] - Transkrypcja|Transkrypcja]]`).
3. **Podsumowanie (Executive Summary):** 3-5 zwięzłych, numerowanych punktów z najważniejszymi wnioskami i decyzjami.
4. **Wizualizacja Przebiegu / Architektury (Mermaid):** Pojedynczy, czytelny diagram `flowchart TD` prezentujący główne wątki spotkania, zależności lub przepływ decyzji (pamiętaj o cytowaniu etykiet krawędzi z nawiasami: `|"Tekst (info)"|`).
5. **Szczegółowe Ustalenia i Obszary Tematyczne (H3):** Rozbicie merytoryczne z podpunktami, analizą opcji i podjętymi decyzjami.
6. **Rejestr Zadań i Odpowiedzialności (Action Items):** Tabela Markdown z kolumnami:
   `| Lp. | Zadanie | Osoba Odpowiedzialna | Obszar / Kontekst | Termin / Status |`
7. **Powiązane Notatki i Pliki:** Wikilinki do projektów, bazy wiedzy i listy zadań (z zachowaniem czystości grafu: notatki szczegółowe nie linkują bezpośrednio do `[[Pulpit]]`).
8. **Tagi:** Na samym końcu (np. `#spotkanie #projekt #ustalenia`).

---

### Krok 4: Automatyczna Propagacja Wiedzy, Zadań i Weryfikacja

Zaraz po zapisaniu plików spotkania:
1. **Synchronizacja Zadań:** Wyodrębnij zadania przypisane do użytkownika z tabeli Action Items i dopisz je do `sejf/Zadania/Zadania.md` (z wikilinkiem do podsumowania spotkania).
2. **Aktualizacja Daily Note:** W dzisiejszej notatce `sejf/Daily Notes/YYYY-MM-DD.md` (w sekcji `## 📝 Co Zrobione & Przebieg Dnia` lub `## 💡 Nowe Ustalenia & Pomysły`) dodaj punkt z wikilinkiem do utworzonego podsumowania oraz 1-2 zdaniowym streszczeniem.
3. **Aktualizacja Projektów i Pamięci:** Jeśli spotkanie dotyczyło konkretnego projektu lub przyniosło nowe procedury do `sejf/Baza Wiedzy/`, zaktualizuj odpowiednie notatki oraz dopisz ważne ustalenia długoterminowe do `.agents/MEMORY.md`.
4. **Weryfikacja Jakości (`vault_lint.py`):** Uruchom `python .agents/scripts/vault_lint.py`, aby potwierdzić poprawne wikilinki, obecność tagów, cytowanie nawiasów w etykietach Mermaid oraz brak znaków pauzy/półpauzy.
