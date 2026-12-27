---
name: vault-lint
description: Audyt higieny sejfu Obsidian. Uruchamiaj na żądanie użytkownika, cyklicznie lub po większych edycjach notatek, aby wykryć naruszenia reguły Pulpitu, martwe wikilinki, osierocone notatki, brakujące tagi, błędy etykiet Mermaid, zakazane pauzy, numery PESEL i kont, brak dzisiejszej notatki oraz przekroczony limit rozmiaru `MEMORY.md`.
---

# 🧹 Skill: Vault Lint (Audyt Higieny i Spójności Sejfu)

Ta umiejętność służy do weryfikacji zdrowia i czystości sejfu Obsidian (`sejf/`). Zapobiega degradacji bazy wiedzy, powstawaniu martwych linków, błędom składni diagramów Mermaid oraz zaśmiecaniu widoku grafu.

---

## 🚀 Sposób Uruchomienia

### Krok 1: Wykonanie audytu
Wykonaj skrypt w terminalu:
```bash
# Pełny audyt całego sejfu (okresowo lub na żądanie)
python .agents/scripts/vault_lint.py

# Szybki audyt tylko świeżo edytowanych notatek (po każdej edycji)
python .agents/scripts/vault_lint.py --changed

# Podgląd zamiany pauz na łączniki (zapis dopiero z --write)
python .agents/scripts/vault_lint.py --fix
```

*Zasada fallbacku:* Jeśli Python nie jest zainstalowany w systemie, przeprowadź audyt ręcznie na plikach Markdown w katalogu `sejf/`, sprawdzając poniższe reguły.

---

## 🔍 Weryfikowane Obszary

1. **Reguła Pulpitu (Higiena Grafu Wiedzy, źródło: `.agents/AGENTS.md`, pkt 2):**
   * Żadna notatka podrzędna (z folderów `Projekty/`, `Baza Wiedzy/`, `Zadania/`, `Spotkania/`, `Daily Notes/`) nie może linkować wstecznie do `[[Pulpit]]`.
   * Tylko `Pulpit.md` linkuje do głównych hubów. Naruszenia są flagowane jako błędy niszczące czytelność grafu powiązań.

2. **Martwe Wikilinki:**
   * Wykrywa odnośniki w formacie `[[Nazwa Notatki]]`, które nie wskazują na żaden istniejący plik w `sejf/`. Przy literówce raport podpowiada najbardziej podobną notatkę.

3. **Osierocone Notatki (Orphans):**
   * Pliki, do których nie prowadzi żaden odnośnik z innych notatek i które same nigdzie nie linkują. Każda notatka powinna być wpięta w sieć wiedzy.

4. **Brakujące Tagi:**
   * Notatki w folderach `sejf/Projekty/` i `sejf/Baza Wiedzy/` muszą posiadać co najmniej jeden tag tematyczny (np. `#projekt`, `#wiedza`).

5. **Puste Notatki:**
   * Pliki o zerowej objętości lub pozbawione treści.

6. **Składnia Etykiet Mermaid (`|"..."|`):**
   * Wykrywa niecytowane nawiasy `(` lub `)` wewnątrz etykiet krawędzi Mermaid `|...|`, które powodują błąd parsera w Obsidianie (np. `|Tekst (info)|` zamiast `|"Tekst (info)"|`).

7. **Zakazane Znaki Pauzy i Półpauzy (Czysta Typografia):**
   * Wykrywa znaki m-dash (`—`) oraz en-dash (`–`) poza blokami kodu, wymuszając stosowanie zwykłych łączników `-` lub dwukropków `:`.

8. **Dane Wrażliwe:**
   * Wykrywa numery PESEL i polskie numery kont z poprawną cyfrą kontrolną. Raport pokazuje tylko końcówkę: nie przepisuj pełnych numerów do rozmowy.

9. **Brak Dzisiejszej Notatki:**
   * Zgłaszany, gdy w `sejf/Daily Notes/` są już notatki dzienne, ale nie ma dzisiejszej. Utwórz ją przez `python .agents/scripts/daily_note.py`.

10. **Limit Rozmiaru `MEMORY.md`:**
    * Plik powyżej 9 KB nie zmieści się w całości w wyniku hooka `SessionStart`.

Stałe wyjątki od reguł zapisuj w `.agents/sejf-wyjatki.txt` (nazwa reguły i wzorzec ścieżki).

---

## 🛠️ Procedura Naprawcza po Audycie

1. **Przedstawienie wyników:** Zaprezentuj użytkownikowi zwięzłe podsumowanie wykrytych uwag.
2. **Propozycja naprawy:**
   * Dla naruszeń Pulpitu: zaproponuj usunięcie linku `[[Pulpit]]` lub zastąpienie go linkiem do właściwego huba kategorii.
   * Dla martwych wikilinków: zapytaj czy utworzyć brakującą notatkę ze szablonu, czy poprawić literówkę w nazwie.
   * Dla osieroconych notatek: zaproponuj powiązanie ich z odpowiednim projektem lub bazą wiedzy.
   * Dla błędów Mermaid: popraw je w plikach. Dla pauz: pokaż podgląd `--fix`, a po zgodzie użytkownika zapisz przez `--fix --write`.
   * Dla danych wrażliwych: zapytaj użytkownika, czy usunąć numer z notatki (zostaje też w historii Gita).
   * Dla przekroczonego limitu `MEMORY.md`: przenieś szczegóły do notatek w sejfie lub do `.agents/memory/`.
3. **Akceptacja i wdrożenie:** Po potwierdzeniu przez użytkownika wprowadź poprawki bezpośrednio w plikach sejfu.
