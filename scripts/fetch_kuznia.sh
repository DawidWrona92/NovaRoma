#!/usr/bin/env bash
# Pobiera Kuźnię Assetów (prywatne repo DawidWrona92/Skills) do katalogu kuznia/ — poza gitem (.gitignore).
# Użycie: bash scripts/fetch_kuznia.sh [ścieżka_do_klona_Skills]   (domyślnie /home/user/skills albo KUZNIA_SRC)
# Kopiowane: modern-pixel/ (generator, adaptery, przepisy, style, materiały, narzędzia, przykłady, testy, SKILL.md, GRA.md),
# shared/, AGENTS.md, LICENSE-INSPIRATIONS.md, PROJECT-PLAN.md (migawka do odczytu), references/reuse/.
# Pominięte: SMOKE_TESTS/, docs/audits, references/concepts (duże, niepotrzebne do pracy).
set -euo pipefail
cd "$(dirname "$0")/.."
SRC="${1:-${KUZNIA_SRC:-/home/user/skills}}"
if [ ! -d "$SRC/.git" ]; then git clone --depth 1 https://github.com/DawidWrona92/skills "$SRC"; fi
SHA="$(git -C "$SRC" rev-parse HEAD)"
rm -rf kuznia && mkdir kuznia
git -C "$SRC" archive HEAD modern-pixel shared AGENTS.md LICENSE-INSPIRATIONS.md PROJECT-PLAN.md references/reuse | tar -x -C kuznia
cat > kuznia/VENDOR.md <<EOV
# Kuźnia Assetów — kopia robocza (poza gitem)

- Źródło: https://github.com/DawidWrona92/Skills (prywatne)
- Commit: $SHA
- Pobrano: $(date -u +%Y-%m-%dT%H:%MZ)
- Skrypt: scripts/fetch_kuznia.sh
- Zasada: kopia jest tylko do odczytu; zmiany w generatorze trafiają do SMOKE-NOTES.md jako opisane rozszerzenia
  (osobny katalog godot/extensions/ albo patch), a do repo Skills wracają dopiero po decyzji właściciela.
EOV
echo "kuznia/ gotowe: $(du -sh kuznia | cut -f1), Skills @ ${SHA:0:8}"
