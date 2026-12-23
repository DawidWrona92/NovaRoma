# Scena referencyjna Painted RTS

Porównanie dla Nova Roma PC wykorzystuje frankońską chatę z kamiennym parterem i ryglówką, kamienną świątynię z ciemnym dachem, dąb, ubitą drogę, trawę i mieszkańca. Przepis sceny zawiera współrzędne, skalę i kadry. Oryginał powstaje z generatorów Canvas w `prototyp/src`. Warianty `neutral` i `painted-rts` korzystają z tej samej geometrii i wektora światła. Rzut podłoża 2:1, położenie obiektów i poziomy oddalenia są wspólne. Oryginał zachowuje własną skalę wysokości oraz wypieczone cienie i proporcje sprite’ów. Modele Kuźni są odpowiednikami, więc między oryginałem a Kuźnią nadal różnią się detale świątyni, dębu i mieszkańca.

## Co wynika z podglądów i kodu

| Oryginał | Kryterium dla portu | Pierwsza próba |
|---|---|---|
| `scena_HD.jpg`, `20_scene.js`, `51_franks.js` | Dachówki w ciepłej czerwieni, szaroniebieski łupek, kremowe pola ryglówki i czytelny rytm murów. Cień z prawej, światło z lewej góry. | Geometria z kitów Kuźni, kolory dachu z przepisu, ciągłe światło i miększy cień. |
| `10_tex.js`, `25_wear.js` | Spoiny i słoje w skali elementu, większe plamy oraz drobne ślady użytkowania. Natężenie zależy od materiału. | Wspólne próbkowanie materiału w 2D i GLB. Na bazowym wzorze są warstwy ziarna, zacieków, zabrudzeń, mchu i pęknięć. |
| `40_nature.js`, `42_ground.js`, `scena_oddalona.jpg` | Dąb czytelny w sylwecie przy oddaleniu, łąka z plamami w wielu skalach, miękkie przejście pobocza. | Wieloskalowy teren i filtrowanie brzegu. Korona dębu wciąż jest bardziej ażurowa, a plamy na drodze ciemniejsze niż w Nova Roma. |
| `arkusz_ludzie.jpg`, `40_nature.js` | Strój, sylweta i rekwizyt rozpoznawalne bez zbliżania kamery. | Wspólny kadr oraz osobny sprite postaci. Uproszczony model ma inną sylwetkę i strój niż oryginał. |

## Uruchomienie

Uruchom z katalogu NovaRoma_2D. Potrzebna jest kopia Kuźni w `kuznia/` (`bash scripts/fetch_kuznia.sh`); `--skills` pozwala wskazać inną. Python wymaga zależności z pliku `kuznia/asset-forge/tests/requirements.txt`. Skrypt oryginału wymaga Playwright i systemowego Chromium; `CHROMIUM` pozwala wskazać inną binarkę.

```bash
node tools/painted-rts/original.cjs
OPENBLAS_NUM_THREADS=1 python tools/painted-rts/forge.py
python tools/painted-rts/contact.py
godot --headless --path godot --editor --import
godot --headless --path godot --script res://tests/check_painted_reference.gd
godot --path godot res://view/painted_reference.tscn
```

W chmurze użyj `NODE_PATH=/workspace/.nova-dev/browser/node_modules`, `/workspace/.nova-dev/venv/bin/python` i katalogów XDG z instrukcji startowej. Arkusze i sprite trafiają do `out/painted-rts/`, a GLB do `godot/generated/`. Ujęcie z Godota można zapisać uruchamiając test na dostępnym ekranie, bez `--headless`, ze ścieżką PNG po `--` i rozdzielczością `960x600`.

## Frankowie · chata

Przepis `godot/assets/franks/hut.json` zachowuje kamienny parter, ryglowe piętro bez nawisu i czerwony dach.
Generator dopasowuje końce belek do pól ryglówki i do połaci, a trzy stopnie prowadzą do progu.
Porównanie wykorzystuje ten sam kąt kamery i skalę rzutu podłoża. Oryginał zachowuje własną skalę pionową.

```bash
node tools/painted-rts/original.cjs --hut
OPENBLAS_NUM_THREADS=1 python tools/painted-rts/frankish_hut.py
godot --headless --path godot --editor --import
godot --path godot res://view/franks_hut.tscn
```

Arkusze trafiają do `out/franks/hut/`. Parametry ryglówki złączonej, podbitki i schodów są w `build_house` na gałęzi Skills `nova-roma/generatory-franki`
(pobranie: `KUZNIA_REF=nova-roma/generatory-franki bash scripts/fetch_kuznia.sh`).

## Frankowie · świątynia karolińska

Model do odbioru korzysta z przepisu `godot/assets/franks/temple.json` i generatora `forge.gen.chapel.build_stone_chapel`
z gałęzi Skills `nova-roma/generatory-franki`. Ma wspólny obrys murów nawy i wieży, otwartą oś wnętrza oraz dobudowaną
półkolistą apsydę. Arkusz pokazuje cztery widoki. Scena Godota pozwala przesuwać i przybliżać kamerę.

```bash
OPENBLAS_NUM_THREADS=1 python tools/painted-rts/frankish_temple.py
godot --headless --path godot --editor --import
godot --path godot res://view/franks_temple.tscn
```

Arkusz i render Godota są w `out/franks/temple/`.

## Frankowie · trzy chaty wiejskie

Modele z `godot/assets/franks/rural_workyards.json` przyjmują wspólną konstrukcję drewnianą z niską podmurówką
i strzechą formowaną z warstw słomy. To stylizacja wczesnośredniowiecznego zaplecza osady, osadzona w realiach
lat 800–900. Obok wejść zaplanowano stanowiska pracy. Drwal ma pień i stos kłód, leśnik grządkę sadzonek
z wejściem w plecionym ogrodzeniu, myśliwy ramę z rozpiętą skórą. Wypiek sprawdza, czy osprzęt zostawia
wolne dojście do drzwi. Trzy budynki można importować jako osobne GLB.

```bash
OPENBLAS_NUM_THREADS=1 python tools/painted-rts/frankish_workyards.py
godot --headless --path godot --editor --import
godot --path godot res://view/franks_workyards.tscn
```

Skrypt wymaga `forge.gen.rural` z gałęzi Skills `nova-roma/generatory-franki`. Gotowe migawki GLB w repo gry pochodzą z pierwotnych generatorów
(lokalny commit `d5ac6222`, który przepadł); generatory odtworzono z tych migawek, więc ponowny wypiek różni się drobnymi detalami strzechy. Arkusz i scena porównawcza są w `out/franks/workyards/`.

Po korekcie modele mają osobne bryły: jednospadową wiatę drwala, czterospadową chatę leśnika z bocznym wejściem
i wyższą chatę myśliwego z poprzecznym, otwartym skrzydłem. Stanowisko myśliwego ma stół z narzędziem i
śladami krwi oraz dwie rozpięte skóry.

Każdy GLB zawiera łóżko (materac 0,86 × 1,90 m) i stół (1,35 × 0,72 m).
Wypiek sprawdza obrysy rzeczywistych siatek mebli względem lica wewnętrznego ścian oraz wolne przejścia.
Arkusz `rzuty-wnetrz.png` zapisuje wymiary i rozmieszczenie wyposażenia. Zbliżenie myśliwego trafia do
`stanowisko-mysliwego.png`.
