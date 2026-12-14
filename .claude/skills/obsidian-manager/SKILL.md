---
name: obsidian-manager
description: Standardy tworzenia, linkowania i zarządzania notatkami w sejfie Obsidian. Używaj przy każdej operacji na plikach w folderze sejf/.
---

# 📚 Skill: Obsidian Manager

Ta umiejętność definiuje standardy formatowania, strukturyzowania oraz linkowania wiedzy w sejfie Obsidian (`sejf/`).

> [!IMPORTANT] Reguły pracy
> Reguły ogólne są wyłącznie w `.agents/AGENTS.md` (sekcja *Zasady Tworzenia i Edycji Notatek*) i obowiązują przy każdej operacji: higiena grafu i reguła Pulpitu (pkt 2), zapis ustaleń (pkt 3), tagi i czysta typografia (pkt 6), struktura folderów i załączniki (pkt 7). Ten skill ich nie powtarza, tylko dodaje szczegóły techniczne.

---

## 1. Architektura Wikilinków (`[[...]]`)
Każda nowo tworzona notatka musi być powiązana z istniejącą siatką wiedzy:
* Używaj formatu `[[Folder/Nazwa Notatki|Wyświetlany Tekst]]` lub bezpośredniego `[[Nazwa Notatki]]`.
* Zawsze linkuj do projektów z folderu `sejf/Projekty/` i tematów z `sejf/Baza Wiedzy/`.
* Gdy wspominasz o zadaniach, twórz link do `[[Zadania/Zadania|Zadania]]`.

---

## 2. Higiena Grafu
Reguła Pulpitu: `.agents/AGENTS.md`, pkt 2. Poza nią notatki łączą się horyzontalnie między sobą (np. projekt łączy się z bazą wiedzy i zadaniem).

---

## 3. Zapis Ustaleń
Zasady zapisu i postępowania przy wątpliwościach: `.agents/AGENTS.md`, pkt 3 i 4 (skill `grilling`).

---

## 4. Standardy Wizualne, Callouts i Mermaid
Stosuj bloki wyróżnień (Callouts) zgodne z Obsidianem:
* `> [!NOTE]`: Ważny kontekst, tło sprawy.
* `> [!TIP]`: Porada, trik, szybsze rozwiązanie.
* `> [!IMPORTANT]`: Kluczowe ustalenie, krytyczny punkt.
* `> [!WARNING]`: Uwaga na błędy, ryzyko, niesprawdzone procedury.

W diagramach **Mermaid** zawsze otaczaj cudzysłowem etykiety węzłów i krawędzi zawierające nawiasy lub znaki specjalne, np. `A -->|"Tekst (info)"| B["Węzeł (1)"]`.

---

## 5. Tagi i Typografia
Zgodnie z `.agents/AGENTS.md`, pkt 6.

---

## 6. Struktura Nowych Notatek w Bazie Wiedzy
Gdy tworzysz nową procedurę lub opis problemu w `sejf/Baza Wiedzy/`, stosuj schemat:
```markdown
# 🛠️ [Nazwa Zagadnienia / Procedury]

> [!NOTE] Opis
> Krótkie 1-2 zdaniowe podsumowanie czego dotyczy ta notatka.

---

## 📋 Wymagania / Kontekst
* 

## ⚙️ Krok po kroku
1. 

## 🔗 Powiązania
* Powiązany projekt: [[Projekty/...]]
* Zadania: [[Zadania/Zadania|Zadania]]

---
#wiedza #procedura
```

---

## 7. Struktura i Załączniki
Zgodnie z `.agents/AGENTS.md`, pkt 7 (granularne podfoldery, załączniki w `sejf/_zasoby/`).
