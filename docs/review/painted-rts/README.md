# Painted RTS — przegląd graficzny Nova Roma PC

Sceny są przeznaczone do obejrzenia w Godocie 4.6 lub nowszym. Po sklonowaniu gałęzi zaimportuj zasoby z katalogu repozytorium:

```bash
godot --headless --path godot --editor --import
godot --path godot res://view/painted_reference.tscn
```

| Temat | Rendery | Scena Godota |
|---|---|---|
| Kierunek Painted RTS | [Porównanie z bliska](style/porownanie-near.jpg), [z daleka](style/porownanie-far.jpg), [render Godota](style/godot.png), [sprite postaci](style/villager.png) | [painted_reference.tscn](../../../godot/view/painted_reference.tscn) |
| Frankońska chata | [Porównanie korekty](hut/korekta.png), [cztery strony](hut/cztery-widoki.png), [render Godota](hut/godot.png) | [franks_hut.tscn](../../../godot/view/franks_hut.tscn) |
| Świątynia karolińska | [Cztery strony](temple/cztery-widoki.png), [render Godota](temple/godot.png) | [franks_temple.tscn](../../../godot/view/franks_temple.tscn) |
| Chaty drwala, leśnika i myśliwego | [Trzy bryły](workyards/trzy-chaty.png), [rzuty wnętrz](workyards/rzuty-wnetrz.png), [stanowisko myśliwego](workyards/stanowisko-mysliwego.png), [render Godota](workyards/godot.png) | [franks_workyards.tscn](../../../godot/view/franks_workyards.tscn) |

Wersje wynikowe do odbioru są w `godot/generated/`. Są samodzielnymi GLB z osadzonymi teksturami.
Scena referencyjna, chata i świątynia zachowują wcześniej wyrenderowane migawki. Przy chacie pozostaje
odnotowany ślad cienia na styku ścian. Zestaw trzech chat wypieczono ponownie z rozszerzeniami Nova Roma na bazie Skills `1fd50930`.

Skrypty i przepisy do ponownego wypieku są opisane w [dokumentacji deweloperskiej](../../../tools/painted-rts/README.md).
