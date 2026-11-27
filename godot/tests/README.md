# godot/tests

Po wygenerowaniu i imporcie GLB według [README_PC.md](../../README_PC.md) uruchom z głównego katalogu repozytorium:

```bash
godot --headless --path godot --script res://tests/check_settlement.gd
```

Test sprawdza siatki GLB i materiały terenu w scenie startowej oraz przesuwanie i zbliżanie kamery. Aby także zapisać PNG,
uruchom test na dostępnym ekranie bez `--headless` i przekaż bezwzględną ścieżkę pliku po `--`.

Docelowe testy zgodności z wersją JS porównają liczby z `tools/scenarios.js` (58 scenariuszy specyfikacji v3.6)
dla tych samych poleceń budowy i tego samego strumienia losowego.
