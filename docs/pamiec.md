# Pamięć agenta

Pamięć to pliki Markdown w repozytorium, więc działa w różnych narzędziach, a jej historię widać w Gicie. Agent nie zapisuje niczego we wbudowanej pamięci narzędzi.

## Co gdzie trafia

| Miejsce | Zawartość |
| --- | --- |
| `.agents/MEMORY.md` | krótki indeks: profil, preferencje, stan aktywnych obszarów i spis plików tematycznych |
| `.agents/memory/<temat>.md` | trwałe zasady z jednej dziedziny, na przykład styl pisania; agent czyta je tylko wtedy, gdy dotyczy ich rozmowa |
| `sejf/` | wszystko inne: ustalenia, decyzje i przebieg pracy |

`MEMORY.md` nie jest dziennikiem: stan obszaru jest nadpisywany, a przebieg zostaje w notatkach dziennych i w Gicie. Aby agent zapisał coś od razu, napisz „zapamiętaj”. Pełne zasady są w [.agents/AGENTS.md](../.agents/AGENTS.md).

## Wczytywanie

- **Claude Code:** hook `SessionStart` z [.claude/settings.json](../.claude/settings.json) dołącza `MEMORY.md` do kontekstu na starcie i po wznowieniu sesji oraz po jej wyczyszczeniu lub skompaktowaniu.
- **Inne narzędzia:** agent sam czyta plik na początku sesji, zgodnie z regułą w `AGENTS.md`.

## Limit 9 KB

`MEMORY.md` powinien mieć najwyżej 9 KB (9216 bajtów), bo Claude Code ucina wynik hooka dłuższy niż 10 000 znaków. Przekroczenie zgłasza [linter](linter.md) jako `memory_too_large`. Wtedy przenieś szczegóły do notatek w sejfie albo do `.agents/memory/`.

## Windows i Git Bash

Hook w Claude Code na Windowsie potrzebuje Git Basha, który instaluje się razem z [Git for Windows](https://git-scm.com/download/win). Bez niego agent przeczyta `MEMORY.md` sam, na podstawie reguły w `AGENTS.md`.

## Przejście ze starszej wersji Sejfmate

1. Usuń z `MEMORY.md` sekcję „Historia Zmian Pamięci”. Przebieg pracy jest w Gicie i w notatkach dziennych.
2. Plik `MEMORY_ARCHIVE.md`, jeśli go masz, możesz zostawić jako archiwum tylko do odczytu.
