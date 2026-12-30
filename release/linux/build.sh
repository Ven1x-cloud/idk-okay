#!/usr/bin/env bash
# ==================================================================
#  Uranium — launcher (Linux)
#
#  De app regelt alles zelf bij eerste start:
#    - maak een virtuele omgeving (.venv)
#    - installeer de afhankelijkheden
#    - haal Ollama + model op
#    - maak een bureaublad-shortcut met icoon
#    - start de tkinter-GUI
#
#  Je hoeft alleen Python 3.11+ te hebben. Draai dit script — het zoekt
#  zelf de repo-root en start de app.
#
#  Argumenten (optioneel):
#    ./build.sh [repo-pad]
#    voorbeeld:  ./build.sh
#                ./build.sh ~/Downloads/idk-okay
# ==================================================================
set -u

# --- Zoek de repo-root (waar uranium.py in zit) ---
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="${1:-}"

if [ -z "$ROOT" ]; then
    # Zoek omhoog naar uranium.py (max 10 niveaus)
    D="$SCRIPT_DIR"
    for _ in $(seq 1 10); do
        if [ -f "$D/uranium.py" ]; then
            ROOT="$D"
            break
        fi
        D="$(dirname "$D")"
        [ "$D" = "/" ] && break
    done
fi

if [ -z "$ROOT" ] || [ ! -f "$ROOT/uranium.py" ]; then
    echo
    echo "  [fout] Kon de repo-root niet vinden (uranium.py missing)."
    echo "         Geef het pad als argument:  ./build.sh <repo-pad>"
    echo "         voorbeeld:  ./build.sh ~/Downloads/idk-okay"
    echo
    read -r -p "Repo-pad: " ROOT
    if [ ! -f "$ROOT/uranium.py" ]; then
        echo "  [fout] Geen geldig repo-pad."
        exit 1
    fi
fi

# --- Python controle ---
PY=""
for c in python3 python; do
    if command -v "$c" >/dev/null 2>&1; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
    echo "  [fout] Python niet gevonden. Installeer Python 3.11+."
    exit 1
fi

echo
echo "  ÔÜø´©Å  Uranium — starten"
echo "  --------------------------------------------------"
echo "  Repo:  $ROOT"
echo
echo "  De app zet zichzelf op (venv + afhankelijkheden + Ollama) en"
echo "  start dan de GUI. Eerste start kan even duren."
echo

# --- Start de app (bootstrap regelt de rest) ---
cd "$ROOT" || exit 1
"$PY" uranium.py

echo
echo "  (App eindigde — sluit het venster als je klaar bent.)"
