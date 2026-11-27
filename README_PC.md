# Nova Roma PC (branch `test/NovaRoma-KuzniaAssetow`)

Edycja PC w Godocie 4 (3D, kamera izometryczna). Zasady i dane przenosimy z wersji webowej (`Nova_Roma.html`, bez zmian),
logikę piszemy od nowa w GDScript (bez skrótów), a całą grafikę generujemy Kuźnią Assetów.

## Uruchomienie sceny osady

W katalogu repozytorium uruchom poniższe polecenia. Pierwsze jest potrzebne, gdy nie masz jeszcze kopii Kuźni.
Użyj Godota 4.6 lub nowszego i środowiska Python z zależnościami Kuźni (`kuznia/modern-pixel/tests/requirements.txt`).

```bash
bash scripts/fetch_kuznia.sh /ścieżka/do/Skills
python scripts/build_godot_assets.py
godot --headless --path godot --editor --import
godot --path godot
```

W chmurze użyj Pythona z `/workspace/.nova-dev/venv/bin/python` i katalogów XDG wskazanych w instrukcji startowej środowiska.
Strzałki przesuwają kamerę, rolka myszy zmienia zbliżenie. Przepis osady jest w `godot/assets/settlement.json`.
Wygenerowany teren, droga, budynki i drzewa trafiają do lokalnego `godot/generated/settlement.glb`.
Scena służy do sprawdzenia importu GLB i sterowania kamerą. Przenoszenie wyglądu ma pierwszeństwo, a ekonomia
pozostaje na koniec.

## Wzorzec graficzny

[Scena referencyjna Painted RTS](tools/painted-rts/README.md) zestawia oryginalną grafikę Canvas z wariantami
`neutral` i `painted-rts` Kuźni w dwóch skalach. Obejmuje też sprite postaci oraz osobną scenę GLB w Godocie.
Produkcja pozostałych assetów zacznie się po odbiorze porównania.

## Struktura
- `godot/` — projekt Godota (`scripts/` logika, `data/` dane JSON, `tests/` zgodność z JS).
- `kuznia/` — kopia Kuźni Assetów (prywatne repo `DawidWrona92/Skills`), **poza gitem**; odtwórz: `bash scripts/fetch_kuznia.sh`.
- `SMOKE-NOTES.md` — dziennik rozwoju silnika (co zadziałało, gdzie zawiodła dokumentacja, rozszerzenia i koszt, różnice względem kanonu).
- Reszta (`Nova_Roma.html`, `prototyp/`, `tools/`, `docs/`) — wersja webowa; referencja i źródło danych wzorcowych.

## Zasady
- Kuźnia jest narzędziem, zasady gry należą do gry. Zmiany w generatorze opisujemy w `SMOKE-NOTES.md` (rozszerzenie i koszt).
- Repo jest publiczne, a Kuźnia prywatna: do commitów nie wklejamy kodu ani danych Kuźni.
- Po każdym etapie: obraz lub działająca scena do oceny, notatka w SMOKE-NOTES.md, STOP do zgody.
