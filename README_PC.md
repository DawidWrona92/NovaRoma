# Nova Roma PC (branch `test/NovaRoma-KuzniaAssetow`)

Edycja PC w Godocie 4 (3D, kamera izometryczna). Zasady i dane przenosimy z wersji webowej (`Nova_Roma.html`, bez zmian),
logikę piszemy od nowa w GDScript (bez skrótów), a całą grafikę generujemy Kuźnią Assetów.

## Uruchomienie przeglądu w Godocie

W katalogu repozytorium uruchom poniższe polecenia w Godocie 4.6 lub nowszym. Repozytorium zawiera
samodzielne migawki GLB z teksturami. Do obejrzenia scen nie trzeba odtwarzać wypieku ani pobierać Kuźni.

```bash
godot --headless --path godot --editor --import
godot --path godot res://view/painted_reference.tscn
```

[Pakiet do przeglądu graficznego](docs/review/painted-rts/README.md) zawiera rendery, listę scen i instrukcje.
Strzałki przesuwają kamerę, a rolka myszy przybliża widok w scenie referencyjnej.

## Wzorzec graficzny

[Scena referencyjna Painted RTS](tools/painted-rts/README.md) zestawia oryginalną grafikę Canvas z wariantami
`neutral` i `painted-rts` Kuźni w dwóch skalach. Obejmuje też sprite postaci oraz osobną scenę GLB w Godocie.
Osobne sceny pokazują także postęp prac nad zabudową Franków.

## Struktura
- `godot/` — projekt Godota (`scripts/` logika, `data/` dane JSON, `tests/` zgodność z JS).
- `kuznia/` — kopia Kuźni Assetów (prywatne repo `DawidWrona92/Skills`), **poza gitem**; odtwórz: `bash scripts/fetch_kuznia.sh`.
- `SMOKE-NOTES.md` — dziennik rozwoju silnika (co zadziałało, gdzie zawiodła dokumentacja, rozszerzenia i koszt, różnice względem kanonu).
- Reszta (`Nova_Roma.html`, `prototyp/`, `tools/`, `docs/`) — wersja webowa; referencja i źródło danych wzorcowych.

## Zasady
- Kuźnia jest narzędziem, zasady gry należą do gry. Zmiany w generatorze opisujemy w `SMOKE-NOTES.md` (rozszerzenie i koszt).
- Repo jest publiczne, a Kuźnia prywatna: kopia kodu i danych źródłowych Kuźni pozostaje lokalna. Repo gry zawiera wynikowe GLB do odbioru.
- Po każdym etapie: obraz lub działająca scena do oceny, notatka w SMOKE-NOTES.md, STOP do zgody.
