# Preset setupu (przykład)

Ten plik opisuje format presetu dla forków zespołowych i firmowych. Aby go włączyć, skopiuj go jako `.agents/setup-preset.md` i dopasuj treść. Gdy preset istnieje, skill `setup` nie proponuje struktury folderów (Krok 2.1), tylko buduje tę poniżej i pyta użytkownika wyłącznie o rolę, ton asystenta i narzędzia.

Zasady formatu:
* Nagłówki sekcji `##` zostaw bez zmian, setup szuka ich po nazwie.
* Reguł pracy agenta tu nie wpisuj: ich jedynym źródłem jest `.agents/AGENTS.md`. Zmiany reguł dla całego zespołu wprowadź w `AGENTS.md` swojego forka.

## Opis organizacji

Przykładowy zespół wdrożeniowy, około 15 osób. Pracujemy w projektach dla klientów, spotkania tygodniowe w poniedziałki, dokumentacja techniczna w bazie wiedzy.

## Struktura folderów

* `Projekty/`: jeden podfolder na projekt klienta.
* `Klienci/`: karty klientów i historia współpracy.
* `Spotkania/`: transkrypcje i podsumowania spotkań.
* `Baza Wiedzy/`: procedury, instrukcje i szablony (`Szablony/`).
* `Zadania/`: aktywne listy zadań.
* `Daily Notes/`: notatki dzienne.
* `_zasoby/`: załączniki i grafiki.

## Domyślne ustalenia

Fakty i preferencje wspólne dla zespołu, które setup zapisze w `.agents/MEMORY.md` obok odpowiedzi użytkownika:
* Wspólne narzędzia zespołu: Git, system zgłoszeń, komunikator firmowy.
* Zespół prowadzi projekty dla kilku stałych klientów jednocześnie.
