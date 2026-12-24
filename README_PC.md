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

## Wszystkie budynki (128 modeli, 4 nacje)

Przepisy to dane w `godot/assets/buildings/` (`common.json`, `<nacja>.json`, `styles.json`), źródła historyczne w
[docs/budynki/ZRODLA.md](docs/budynki/ZRODLA.md), a lista modeli z obrysami, wejściami i tabelą masek murów w `godot/data/buildings.json`.
Modeli GLB nie ma w gicie (to wynik wypieku); trzeba je wypiec, co wymaga dostępu do prywatnego repo Kuźni. Modele dzielą tekstury
z `godot/generated/buildings/textures/`, a gra ładuje je jako zaimportowane sceny (ustawienia w `godot/project.godot`):

```bash
KUZNIA_REF=nova-roma/generatory-franki bash scripts/fetch_kuznia.sh
python tools/painted-rts/buildings.py --glb --jobs 4          # ok. 1-2 min na 4 rdzeniach; ok. 105 MB
godot --headless --path godot --import                        # tekstury i modele do Godota (raz po wypieku)
python tools/painted-rts/buildings.py --sheets out/buildings  # arkusze przeglądowe
godot --headless --path godot --script res://tests/check_buildings.gd
godot --path godot res://view/buildings_gallery.tscn          # strzałki, rolka, 1–4 = nacja, Z zużycie, B burza, N naprawa
```

Zużycie budynków ma dwie części. Powierzchnie (brud, zawilgocenie, zacieki, mech, na pustyni piasek) liczy
`godot/shaders/wear.gdshader`. Urwane gonty, dziury w strzesze, połamane płoty i łaty są w modelach jako warstwy z Kuźni
(`forge.gen.decay`). Jedno i drugie ustawia `BuildingState.apply(model, zużycie, stan)` z `godot/view/building_state.gd`.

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
