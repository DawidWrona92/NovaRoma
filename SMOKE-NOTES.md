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

- **2026-11-27 — pierwsza scena w Godocie.** Przepis osady z terenem, drogą, trzema budynkami i drzewami
  daje GLB z 149 908 trójkątami. Godot 4.7.2 zaimportował 183 instancje siatki. Test sceny startowej
  potwierdził kamerę ortograficzną, przesuwanie i zmianę zbliżenia. Walidator Khronos zgłosił zero błędów i ostrzeżeń.
  Render OpenGL zapisano lokalnie w `out/review/osada-godot.png`.

- **2026-11-27 — próba Painted RTS.** Porównanie oryginalnych generatorów Canvas z `neutral` i `painted-rts`
  obejmuje dwa zbliżenia i te same role obiektów. Nowe próbkowanie materiałów i ciągłe światło są w roboczej
  gałęzi `feat/painted-rts` repo Skills. Eksport sceny zawiera 140 912 trójkątów. Godot 4.7.2 wczytał
  151 powierzchni z teksturami, w tym teren, a walidator Khronos zgłosił zero błędów i ostrzeżeń.
  Różnice w sylwecie postaci, koronie drzewa i barwie drogi pozostają widoczne. Przed produkcją assetów czekamy
  na ocenę sceny. Ekonomia zostaje na koniec.

- **2026-12-23 — aktualizacja Kuźni do `main` `8b4150e3`.** Przebudowa układu: `modern-pixel/mpx` → `asset-forge/forge`, doszły
  `animation-forge/`, `creature-forge/`, `terrain-forge/`, `vehicle-forge/`, jest `asset-forge/SPIS.md`. `fetch_kuznia.sh` bierze teraz
  najnowszy `main` (23 MB). `house.py` działa z nowej kopii. `build_godot_assets.py` po zmianie nazw importów wypiekł osadę: 150 008
  trójkątów (poprzednio 149 908); wynik sprawdzony tylko liczbowo (bez Godota), zapisany GLB zostawiony bez zmian.
  **Braki:** generatorów `chapel` i `rural` (świątynia karolińska, chaty drwala, leśnika i myśliwego) nie ma na żadnej zdalnej gałęzi
  Skills, więc tych modeli nie da się teraz wypiec od nowa; gotowe GLB w `godot/generated/` są bez zmian. Skrypty `tools/painted-rts/`
  nadal wskazują stary układ `mpx`.

- **2026-12-23 — odtworzenie utraconych generatorów.** `chapel`, `rural` i dodatki do `build_house` istniały tylko w lokalnym commicie,
  którego nie wypchnięto. Wzorcem były zapisane GLB (porównanie obiekt po obiekcie: nazwa, materiał, liczba trójkątów, obrys, tolerancja 15 mm).
  Wynik: chata frankońska 78/78 zgodnych, świątynia 36/36, obejścia drwala 31/32, leśnika 31/31, myśliwego 39/42 (różnice: losowy układ
  snopków strzechy i 2 cm na wiązaniu jednej ramy). Skrypty `tools/painted-rts/` przepięte na `forge`, wszystkie cztery uruchomione
  na kopii projektu. Zatwierdzonych GLB nie nadpisano. Godota nie było, więc importu nie sprawdzono.
  **Wniosek:** rozszerzenie generatora wypychać do Skills w tym samym dniu, inaczej przepada razem ze środowiskiem.
- **2026-12-23 — audyt nowej Kuźni na scenie referencyjnej.** `forge.py` zgłasza `entrance_blocked:stone_hall|stone_tower`
  (drzwi domu wychodzą na wieżę świątyni). Scena się wypieka, przepisu jeszcze nie poprawiono.
- **2026-12-23 — uwaga Dawida: świątynia za mała** wobec chat (nawa 3,65 m szerokości, chata leśnika 5,1 m w murach). Wymiary pochodzą
  z zatwierdzonego `temple.json`, odtworzenie jest z nim zgodne. Przygotowany podgląd większego wariantu (nawa 5,6 × 9,0 m, dach wieży
  ok. 9,7 m); czeka na decyzję. **Wniosek:** nowe budynki oceniać obok chaty i człowieka w tej samej skali, nie w osobnych kadrach.

- **2026-12-23 — wszystkie budynki w nowym stylu (128 modeli, 4 nacje).** Przepisy jako dane (`godot/assets/buildings/`), jeden
  skrypt `tools/painted-rts/buildings.py`: zbudowanie wszystkich modeli trwa ok. 15 s, kontrola obrysu i drzwi względem katalogu gry bez
  uwag. Elementy murów: 6 kształtów na nację, tabela masek 0–15 w `godot/data/buildings.json`. Źródła: `docs/budynki/ZRODLA.md`.
  Zadziałało od razu: gotowe `chapel`, `architecture.build_house`, chata pod strzechą, palisada, rekwizyty, kramy.
  Kuźnia Replik (gałąź `wip/replica-caracal-10b`) posłużyła tylko jako procedura (wariant → dokumentacja → wymiary → model → porównanie).

- **2026-12-24 — import w Godocie 4.6.3 sprawdzony.** Instalator Kuźni (`tools/install_godot.py`) zadziałał w kontenerze od razu.
  `godot/tests/check_buildings.gd` wczytał 128 GLB (1 161 101 trójkątów, ok. 400 MB), rozmiary zgodne z manifestem, 0 uwag;
  zrzuty galerii (OpenGL, llvmpipe) wyglądają jak rendery Kuźni. Wypiek: 1168 s na 4 rdzeniach.
  Test w Godocie wykrył pusty model `wall_post` (Frankowie, Saraceni), którego nie złapał test generatora ani kontrola obrysu
  (pusta scena „mieści się” w polu). Poprawione w `a5158444`; skrypt i test odrzucają teraz puste modele.
  **Do zrobienia przed grą:** 400 MB GLB to dużo — tekstury wspólne dla wielu modeli albo rzadsze teksele.
  Zrobione tego samego dnia — niżej.

- **2026-12-24 — optymalizacja rozmiaru.** Wspólne kafle tekstur dla całego zestawu, scalenie nieruchomych obiektów, usunięcie
  niewidocznych spodów, rzadsze teksele ziemi (`--texel-scale 8`). Pomiar: wszystkie 128 modeli, te same ustawienia importu.

  | | przed | po |
  |---|---|---|
  | pliki GLB (+ wspólne PNG) | 392 MB | 99 + 5,5 MB |
  | po imporcie w Godocie (trafia do gry) | 891 MB | 76 MB |
  | tekstury w pamięci karty | 861 MB | 44 MB |
  | wywołania rysowania (wszystkie modele na ekranie) | 6274 | 3308 |
  | wypiek na 4 rdzeniach | 942 s | ok. 70 s |

- **Ludzie (Kuźnia Replik, przypięty commit `cdbc006e`):** ubranie z przepisu postaci, warianty tej samej postaci
  i osobne przedmioty z kartą źródeł zadziałały. Gotowe: Wikingowie z X w. (łucznik, tarczownik przyjęty jako wzór,
  włócznik). Przepisy są w prywatnym repozytorium Skills, nie tutaj. Do gry jeszcze ich nie wstawiłem.
- **Broń w dłoniach:** każdy żołnierz to jeden GLB z klipem `stand`, a sprzęt wisi na kościach i idzie za ruchem.
  Kinematyka szkieletu z Kuźni wystarczyła; pozy i zaginanie palców to nasz skrypt (w Skills).
- **Druga frakcja (Frankowie)** powstała na tym samym kodzie postaci: nowe są przepisy, sprzęt i pozy. Sam wąs (`mustache`)
  wychodzi dobrze. Łuskę, obszycie tunik i wiązanie owijaczy trzeba było malować na gotowej teksturze.
- **Trzecia frakcja (Saraceni)**: ten sam kod postaci. Lamelki i opaski na rękawach to tekstura na osobnej warstwie ubrania,
  turban to osobny przedmiot. Źródeł z wymiarami jest tu dużo mniej niż dla Wikingów i Franków; szabla w IX w. była w kalifacie
  rzadkością (większość mieczy prosta).
- **Czwarta frakcja (Słowianie)**: ten sam kod postaci. Hełm (szyszak z Giecza) i włócznia (jezioro Lednica) mają
  wymiary z publikacji muzealnej; łuk, topór i strój to głównie domysł. Osobnego „słowiańskiego miecza” źródła nie znają.
  Braki Kuźni: nie ma owijaczy ani haftu (malowane na teksturze), postać nie może mieć mniej niż 25 lat.
- **Mieszkańcy (próbka: Słowianie)**: dziesięć zawodów z narzędziami, czytelnych z kamery gry. Strój i narzędzia to
  głównie domysł. Rozszerzenia i braki Kuźni:
  - dziewięć modeli narzędzi i naczyń zrobionych od zera; fartuch malowany, chusta to kaptur;
  - długa spódnica z `wool_tunic` wychodzi z klapami między nogami, więc dół jest wycinany i zastępowany kloszem;
  - kobiety dostają brodę, jeśli nie wpisać wprost `"none"`;
  - skóra rąk i szyi kobiet przychodzi bez tekstury i w rendererze zgodności Godota jest za ciemna (poprawione po eksporcie);
  - 81–122 tys. trójkątów i 8,5–12,5 MB na postać; brak animacji pracy i chodu w długiej sukni.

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
- **Kolory terenu w GLB:** statyczny eksport nie przenosi proceduralnego wzoru podłoża, a Godot 4.7.2
  zaimportował kolory wierzchołków z wyłączonym użyciem w albedo. Skrypt wypieku przypisuje trójkątom warianty
  palety terenu Kuźni, a scena Godota włącza kolory wierzchołków dla tych materiałów. Detale tekstury pozostają do osobnego etapu.

- **Styl `painted-rts` dokłada mech sam**, niezależnie od wilgotności materiału (`weathered(..., moisture=0)`): saraceńskie mury zieleniały.
  Poprawka: materiał o wilgotności 0 nie zarasta.
- **Palisada niższa niż 1,85 m** miała drugą belkę na sztywnej wysokości 1,65 m, czyli nad palami. Poprawka w generatorze.
- **Czas eksportu GLB** nie jest nigdzie opisany: przy `texel_scale=1` model trwa ok. 2 min, przy 2,3 ok. 30 s; większość to kompresja PNG.
  Nastawa `budget.character.glb.texel_scale` działa też dla scen statycznych, choć nazwa sugeruje tylko postacie.
- **Godot Compatibility nie przelicza kolorów wierzchołków z liniowych** (glTF `COLOR_0` jest liniowy): wychodzą dużo za ciemne.
  Skrypt importu `godot/import/vertex_colours.gd` zapisuje je jako sRGB i ustawia `vertex_color_is_srgb`.
- **Skrypt importu, który podmienia powierzchnie siatki, musi usunąć `shadow_mesh`.** Inaczej stara siatka cieni (z kompresją
  pozycji) zostaje i model rzuca tylko strzępy cienia. Bez komunikatu błędu; wyszło dopiero w porównaniu obrazów.
- **Wzory Kuźni dobierają grubość linii do `px_per_m`** (domyślnie 24 px/m, jak mały sprite). Kto liczy wzór poza renderem
  i wypiekiem atlasów, musi to ustawić (`materials.shading`), inaczej spoiny wychodzą grube jak bloki. Dokumentacja o tym milczy.
- **Domyślny import tekstur w trybie bez okna** nie włącza kompresji ani mipmap; ustawione w `[importer_defaults]` projektu.
- **Parametry shadera „na instancję” w Godocie mają twardy limit** (4096 miejsc, czyli ok. 256 siatek w trybie Compatibility).
  Na małej próbce działały, przy kilkudziesięciu budynkach sypnęły błędami. Zużycie idzie więc stopniami we współdzielonych materiałach.
- **Kuźnia miała starzenie materiałów (`weathered`), ale żadnych uszkodzeń budynków**, a przy wspólnych teksturach starzenie znika.
  Dach z darni ma materiał `ground` (tak samo jak ziemia), a płot żerdziowy to `rail_*`, nie `fence_*` — oba wyszły dopiero na obrazie.
- **`contact_sheet`** przy wielu dużych modelach daje bardzo szeroki obraz; arkusze przeglądowe skrypt składa sam.

- **Ludzie:** `replica.py check` porównuje eksport z przepisem, nie z zabytkiem; bez nakładek na zdjęcia nie mówi nic
  o wierności. Klip `rest` z eksportu trzyma ręce za tułowiem. Poniżej 25 lat postaci nie ma, o czym mówi dopiero błąd.
  `correction_samples` dawało czarne dziury w ubraniu w nowej pozie, `hide` nie usuwało rzęs z eksportu.
  Dodanie nowej tekstury przez `cloth.File` bez `smooth()` kończy się błędem, który nie mówi, czego brakuje.
  Koszula pod kolczugą przebija ją bez ostrzeżenia, jeśli kolczuga nie ma własnej spódnicy. Kontrola siatki odrzuca części
  o wspólnych krawędziach jako `nonmanifold`.

## 3. Rozszerzenia i koszt

Wykonane (gałąź Skills `nova-roma/generatory-franki`, commit `ef5c588`, jeszcze nie w `main`; razem 843 wiersze):

| Rozszerzenie | Koszt (wiersze diffu) |
|---|---|
| `forge.gen.rural`: chata pod strzechą, wiata, rama do skór, stół oprawczy, grządka | 290 |
| `forge.gen.chapel`: kamienny kościół z wieżą i apsydą | 227 |
| `build_house`: ryglówka złączona, podbitka, schody, komin z przewodem | 204 |
| materiał `straw_dry`, przykład `rural_yard.py`, testy, SPIS, właściciele plików | ok. 120 |

Lista tego, co jeszcze trzeba będzie dopisać (szacunek S/M/L/XL, nie wykonane):

| Rozszerzenie | Po co | Szacunek |
|---|---|---|
| Kity budynków Nova Roma (ok. 88 typów × 4 nacje) jako dane (przepisy z brył) albo generatory | cała zabudowa | XL |
| Zbroje: skórzana, kolczuga, lamelkowa; hełmy nacji | wojsko (Punkt 17) | L |
| Broń: halabarda, kusza, łuk, topór, sejmitar, miecze nacji (m.in. Ulfberht) | wojsko | L |
| Mury i bramy modułowe (warianty sąsiedztwa) w 4 stylach nacji | mury, bramy | M |
| Okręt i przystań (woda), młyn z ruchomymi skrzydłami (osobne części) | budynki specjalne | M |
| Pola, sady, zagrody jako obiekty o zmiennym wzorze | produkcja | M |
| Eksport pojedynczego budynku do GLB z metadanymi (obrys, wejście, punkty dymu, okna) | pipeline gry | S–M |

Wykonane 2026-12-23 (gałąź `nova-roma/generatory-franki`, commit `fa973e00`, nie w `main`):

| Rozszerzenie | Koszt (wiersze) |
|---|---|
| `forge.gen.historic_build`: domy (10 rodzajów ścian, 6 dachów), domy łodziowate, wieże, mury | 775 |
| `forge.gen.historic_works`: urządzenia i zagrody (kopalnie, pola, młyn wodny, minaret, okręt, idole…) | 811 |
| `forge.gen.compound`: działka z przepisu, style kultur, klimat, elementy murów, kontrola obrysu | 222 |
| przykład, przepis, testy, SPIS, właściciele | ok. 200 |
| poprawki wspólnego kodu (`painted`, `buildings`) | 7 |

Po stronie gry: przepisy ok. 740 wierszy JSON, skrypt 251 wierszy. Testy dotknięte zmianami przeszły; pełnego zestawu Kuźni nie uruchomiono.

Dopisane 2026-12-24 (commit `de95234b`): **czytelność budynków.** Przegląd bez podpisów pokazał, że wiele zawodów to ta sama
chata z drobiazgiem obok (drwal, leśnik, myśliwy, zbieracz, traper prawie nie do odróżnienia). Przyczyny: chata zajmowała
większość działki, rekwizyty były w skali 1:1, a wiaty zasłaniały to, co pod nimi.

| Rozszerzenie | Koszt |
|---|---|
| `forge.gen.historic_trades`: 22 duże znaki zawodów (zwierzęta, drewno, jedzenie, tkaniny, świece, metal, łaźnia) | ok. 430 wierszy |
| przepisy gry: ok. 25 typów przebudowanych | przepisy JSON |

| `forge.tiled_texture`: bezszwowe kafle wzorów wspólne dla zestawu; `export_scene_glb(shared_textures=…, merge_objects=True)` | ok. 300 wierszy z testami i przykładem |
| gra: skrypt importu (kolory, cienie), galeria na zaimportowanych scenach, usuwanie niewidocznych spodów | ok. 70 wierszy |

Zadziałało od razu: krowa z `creature_forge` jako statyczny element obejścia. Brakowało: wielbłąda, jelenia i narzędzi do
sprawdzania czytelności (arkusz w skali gry robiliśmy własnym skryptem). **Propozycja dla Kuźni:** dym, para i ogień jako
punkty emisji w metadanych modelu — ruch bardzo pomaga rozpoznać piekarnię, hutę, mielerz i łaźnię.

Dopisane 2026-12-24: **zużycie i życie budynków** (prośba właściciela: żywy świat zamiast makiety).

| Rozszerzenie | Koszt |
|---|---|
| Kuźnia `forge.gen.decay`: stare łaty, chwasty, szkody po burzy i naprawy jako warstwy; `merged_static` trzyma warstwy osobno | ok. 670 wierszy z testem (7) i przykładem, karta, SPIS |
| gra: `shaders/wear.gdshader` (brud, zawilgocenie, zacieki, mech, pęknięcia, na pustyni piasek), `view/building_state.gd`, import, galeria | ok. 210 wierszy |

| Pomiar (128 modeli) | przed | po |
|---|---|---|
| GLB | 99 MB | 110 MB |
| po imporcie w grze / z tego tekstury | 76 / 44 MB | 82 / 44 MB |
| trójkąty (wszystkie warstwy) | 1,23 mln | 1,37 mln |
| wywołania rysowania w zwykłym stanie | 3308 | 3876 |

Zużycie powierzchni nie zwiększa plików ani tekstur (liczy je shader), koszt po stronie karty graficznej nie jest zmierzony
(tylko llvmpipe). Stopnie zużycia: 0 nowy, 0,25–0,75 zamieszkany, 1 zaniedbany; sąsiednie budynki różnią się same, z położenia.
Gra może przełączać stan budynku: cały, po burzy, naprawiony. Słabe strony: na ciemnym drewnie i kamieniu zacieków prawie
nie widać, a szkoda po burzy z daleka jest mała. Elementy murów dostają tylko shader (bez wyłomów).

- **Ludzie:** własna tekstura kolczugi, własne przedmioty (hełm, tarcze, miecz, łuk, włócznia, kołczan, nóż, czapka)
  i własny skrypt renderu. Postać ze sprzętem ma ok. 127–182 tys. trójkątów
  i 12–21 MB, więc przed wstawieniem do gry potrzebny jest LOD i mniejsze tekstury.

## 4. Różnice względem kanonu

- Kanon Kuźni (AGENTS/PLAN): Godot jako silnik gier z 3D; generator rozwijany jako narzędzie, a zmiany generatora wracają do repo Skills po
  odbiorze właściciela. Tu: ten sam kierunek (GLB + Godot); rozszerzenia generatora idą na osobną gałąź repo Skills, a do `main`
  po odbiorze (kod Kuźni nie może trafić do publicznego repo gry).
- Kanon: „bez warstw zgodności i wyjątków per przykład”. Zachowujemy: nowe budynki jako dane/generatory na wspólnym `Mesh/Scene`.
- Kanon: Kuźnia ma pierwszeństwo jako generator, gra ustala zasady. Zachowujemy: logika Nova Roma jest napisana od nowa w GDScript,
  nie przez warstwę JS.
- Odstępstwo organizacyjne: repo gry jest publiczne, Kuźnia prywatna → kopia poza gitem, odtwarzana skryptem.

- 2026-12-23: świadome różnice wobec sprite'ów 2D: Frankowie mają młyn wodny zamiast wiatraka; Dwór Franków to kamienny dom w ogrodzeniu
  z kamienną bramą (wg spisu Asnapium), bez muru z blankami; kościół ma wejście od wschodu (jak w grze), więc apsydę na zachodzie.

- 2026-12-24: cena wspólnych tekstur — ściany i dachy nie mają już mchu, zawilgoceń ani zacieków (powtarzałyby się w pasy),
  są czystsze i trochę jaśniejsze. Ziemia zachowuje własną teksturę. Przywrócone tego samego dnia shaderem w silniku
  (szum w przestrzeni świata), bez powiększania tekstur — patrz „zużycie i życie budynków”.

## 5. Informacyjnie (przyszłość, nie zadanie)

Stara Nova Roma jest grą przeglądarkową (Canvas 2D, sprite'y malowane proceduralnie w przeglądarce, wszystko w jednym pliku HTML).
W przyszłości Kuźnię Assetów trzeba będzie dostosować do:
- **wypieku 2D** (izometryczne sprite'y z kierunkami `sw/nw/ne/se`, atlasy, obrys, wejście, okna i punkty dymu w manifeście), oraz
- **wypieku pod gry webowe** jak stara Nova Roma: mała liczba kolorów, kwantyzacja/WebP, budżet rozmiaru (artefakt/plik HTML ≈ 16 MB),
  ładowanie przez adapter bez zależności, bez Godota.
Kuźnia ma już adapter Canvas 2D i atlasy v2, więc to rozszerzenie, nie nowy projekt; do ustalenia po etapie PC.

- **2026-11-27 — frankońska chata do odbioru.** Oryginalny sprite z Nova Roma posłużył za odniesienie dla kamiennego parteru,
  ryglowego piętra i czerwonego dachu. Nowy przepis korzysta z docinanych belek, podbitki, trzystopniowego wejścia i otwartego przewodu kominowego.
  Próbki oryginał / przed / po i cztery widoki są w `out/franks/hut/`. Świątynia czeka na zakończenie odbioru chaty.

- **Korekta po uwagach do chaty:** lica obu kondygnacji wyrównane. Ryglówka ma ciągłe słupy i lustrzane zastrzały
  w wolnych polach. Mur w narożach łączy się po skosie w grubości ściany. Przekrój komina zmniejszono z 0,80 do 0,47 m.

- **Odbiór chaty:** Dawid zaakceptował model i potwierdził, że ślad cienia na styku ścian nadal jest widoczny w Godocie. Usterka pozostaje otwarta.

- **Świątynia frankońska do odbioru:** model karoliński od podstaw. Ciągłe mury nawy i wieży, półkoliste otwory z klińcami,
  zachodnia wieża wejściowa oraz wschodnia apsyda. Test promienia sprawdza oś od otwartej bramy przez nawę do wnętrza apsydy.
  Godot wczytał tekstury GLB. Kadry w `out/franks/temple/`.

- **Trzy frankońskie chaty wiejskie do odbioru:** drwal, leśnik i myśliwy w jednej rodzinie drewnianych budynków
  ze strzechą, stylizowanej na okres 800–900. Role rozróżniają stos kłód z pniem, ogrodzona grządka sadzonek
  i rama do suszenia skóry. Wypiek sprawdza wolne dojścia do drzwi. Każda chata ma własny GLB.
  Dwa ujęcia per obiekt i wspólny render Godota są w `out/franks/workyards/`.

- **Korekta trzech chat:** osobne bryły i stanowiska pracy. Wnętrza mierzone od lica ścian:
  drwal 4,34 × 3,14 m, leśnik 4,74 × 3,29 m, myśliwy 3,64 × 4,19 m. Modele zawierają łóżko i stół.
  Skrypt sprawdza obrysy mebli oraz dojścia. Myśliwy ma otwarte skrzydło robocze ze skórami i stołem ze śladami obróbki.
