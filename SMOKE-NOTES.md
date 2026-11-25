# SMOKE-NOTES — Nova Roma PC na Kuźni Assetów

Dziennik rozwoju silnika prowadzony na bieżąco (branch `test/NovaRoma-KuzniaAssetow`). Wpisy: czas → czynność → oczekiwane →
rzeczywiste → decyzja/dowód. Repo jest publiczne, a Kuźnia prywatna, więc opisujemy zachowanie i API, bez wklejania jej kodu.

Środowisko pierwszych prób: kontener Linux, 4 rdzenie, Python 3.13.18, NumPy 2.5.3, Pillow 13.0.0 (CI Kuźni przypina 3.11 / 2.3.5 / 11.3.0),
Kuźnia z repo Skills `fea83d52` (kopia w `kuznia/` poza gitem, `scripts/fetch_kuznia.sh`). Godota w kontenerze nie ma.

## 1. Co zadziałało od razu

- **2026-11-25 — kopia robocza.** `git archive` z klona Skills daje 8,7 MB (generator, adaptery, przepisy, style, materiały, narzędzia, testy,
  dokumentacja bez smoke testów i audytów). Przykład `house.py` uruchomiony z kopii bez żadnych poprawek ścieżek.
- **Budynek w 8 kierunkach:** chata (kit `cabin`) przy 28 px/m, pełny atlas z warstwami koloru, normalnych, głębi, części i materiałów,
  manifest bez błędów i ostrzeżeń: ok. 1,9 s całego procesu. Wygląd czytelny, dach, komin, okna i cokół poprawne we wszystkich widokach.
- **Styl `bright-rts`** wybrany samą nazwą (`style="bright-rts"`), bez rejestracji. Chata 4 × 3,2 m przy 21 px/m, 4 kierunki: 0,6 s,
  klatka 142×148 px, kolor 31 KB (razem z warstwami ok. 85 KB); ma też warstwy emisji i cienia.
- **Scena statyczna do GLB** (`compose_scene` + `export_scene_glb`, budżet `rts`): chata, magazyn, palisada, dąb → 4,4 MB; kompozycja 0,8 s,
  eksport 36,5 s (bez Godota nie wiem, ile z tego to impostory). Przepis jako dane (JSON/dict), bez kodu.
- **Rejestr kitów** (`list_kits`) daje od razu przegląd: budynki (chata, dom, karczma, magazyn, gildia, zamek, namiot, stragan…),
  linie (palisada, płot), drzewa i krzewy, skały, rekwizyty.

## 2. Gdzie dokumentacja zawiodła

- **Kierunki sprite'a a izometria.** Atlas z `directions=4` ma kierunki `s,w,n,e` i są to widoki *ortogonalne* (budynek „od frontu”). Budynek na
  mapie izometrycznej widać po przekątnej, czyli w widokach `sw/nw/ne/se` z atlasu 8-kierunkowego. Dokumentacja nie mówi tego wprost; łatwo
  wypiec 4 kierunki, które nie pasują do siatki 2:1. Dla wersji 3D (GLB) problem znika, ale warto go zapisać. *Do sprawdzenia:* czy `directions`
  przyjmuje listę kątów z przesunięciem 45° (doc mówi, że tak, nie pokazuje przykładu).
- **Brak mapy „co jest gotowe do gry strategicznej”.** Plan i SKILL opisują scenę gry (kafle tła, okluzja) dla scen statycznych; dla mapy
  dynamicznej (stawianie, burzenie, zmiana terenu) nie ma opisu ani przykładu. Droga: sprite'y/GLB obiektów + własny teren w silniku gry.
- **Wersje bibliotek:** instrukcje podają przypięte numpy 2.3.5 i Pillow 11.3.0; lokalnie 2.5.3 / 13.0.0 działa, ale zgodność bajtowa z ich
  wzorcami nie jest gwarantowana (dokumentacja sama rozróżnia zgodność w ustalonym środowisku).
- **Godot:** tylko wzmianka o 4.6.3 i instalatorze (`tools/install_godot.py`, weryfikuje sumy); przykładów nie mogłem uruchomić — brak Godota
  w kontenerze. Pierwszy test importu to zadanie następnego kroku.

## 3. Rozszerzenia i koszt

Dotąd **żadnego rozszerzenia generatora**. Wstępna lista tego, co wiemy, że trzeba będzie dopisać (szacunek S/M/L/XL, nie wykonane):

| Rozszerzenie | Po co | Szacunek |
|---|---|---|
| Kity budynków Nova Roma (ok. 88 typów × 4 nacje) jako dane (przepisy z brył) albo generatory | cała zabudowa | XL |
| Zbroje: skórzana, kolczuga, lamelkowa; hełmy nacji | wojsko (Punkt 17) | L |
| Broń: halabarda, kusza, łuk, topór, sejmitar, miecze nacji (m.in. Ulfberht) | wojsko | L |
| Mury i bramy modułowe (warianty sąsiedztwa) w 4 stylach nacji | mury, bramy | M |
| Okręt i przystań (woda), młyn z ruchomymi skrzydłami (osobne części) | budynki specjalne | M |
| Pola, sady, zagrody jako obiekty o zmiennym wzorze | produkcja | M |
| Eksport pojedynczego budynku do GLB z metadanymi (obrys, wejście, punkty dymu, okna) | pipeline gry | S–M |

## 4. Różnice względem kanonu

- Kanon Kuźni (AGENTS/PLAN): Godot jako silnik gier z 3D; generator rozwijany jako narzędzie, a zmiany generatora wracają do repo Skills po
  odbiorze właściciela. Tu: ten sam kierunek (GLB + Godot), ale rozszerzenia powstają najpierw w tym repo i dopiero potem wracają.
- Kanon: „bez warstw zgodności i wyjątków per przykład”. Zachowujemy: nowe budynki jako dane/generatory na wspólnym `Mesh/Scene`.
- Kanon: Kuźnia ma pierwszeństwo jako generator, gra ustala zasady. Zachowujemy: logika Nova Roma jest napisana od nowa w GDScript,
  nie przez warstwę JS.
- Odstępstwo organizacyjne: repo gry jest publiczne, Kuźnia prywatna → kopia poza gitem, odtwarzana skryptem.

## 5. Informacyjnie (przyszłość, nie zadanie)

Stara Nova Roma jest grą przeglądarkową (Canvas 2D, sprite'y malowane proceduralnie w przeglądarce, wszystko w jednym pliku HTML).
W przyszłości Kuźnię Assetów trzeba będzie dostosować do:
- **wypieku 2D** (izometryczne sprite'y z kierunkami `sw/nw/ne/se`, atlasy, obrys, wejście, okna i punkty dymu w manifeście), oraz
- **wypieku pod gry webowe** jak stara Nova Roma: mała liczba kolorów, kwantyzacja/WebP, budżet rozmiaru (artefakt/plik HTML ≈ 16 MB),
  ładowanie przez adapter bez zależności, bez Godota.
Kuźnia ma już adapter Canvas 2D i atlasy v2, więc to rozszerzenie, nie nowy projekt; do ustalenia po etapie PC.
