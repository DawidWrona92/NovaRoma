# Nova Roma PC (branch `test/NovaRoma-KuzniaAssetow`)

Edycja PC w Godocie 4 (3D, kamera izometryczna). Zasady i dane przenosimy z wersji webowej (`Nova_Roma.html`, bez zmian),
logikę piszemy od nowa w GDScript (bez skrótów), a całą grafikę generujemy Kuźnią Assetów.

## Struktura
- `godot/` — projekt Godota (`scripts/` logika, `data/` dane JSON, `tests/` zgodność z JS).
- `kuznia/` — kopia Kuźni Assetów (prywatne repo `DawidWrona92/Skills`), **poza gitem**; odtwórz: `bash scripts/fetch_kuznia.sh`.
- `SMOKE-NOTES.md` — dziennik rozwoju silnika (co zadziałało, gdzie zawiodła dokumentacja, rozszerzenia i koszt, różnice względem kanonu).
- Reszta (`Nova_Roma.html`, `prototyp/`, `tools/`, `docs/`) — wersja webowa; referencja i źródło danych wzorcowych.

## Zasady
- Kuźnia jest narzędziem, zasady gry należą do gry. Zmiany w generatorze opisujemy w `SMOKE-NOTES.md` (rozszerzenie i koszt).
- Repo jest publiczne, a Kuźnia prywatna: do commitów nie wklejamy kodu ani danych Kuźni.
- Po każdym etapie: obraz lub działająca scena do oceny, notatka w SMOKE-NOTES.md, STOP do zgody.
