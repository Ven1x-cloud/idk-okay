#!/usr/bin/env bash
# =====================================================================
#  Uranium — Linux build (eerste bestand in deze map)
#  Bouwt een staand Uranium-applicatiebestand. Draai dit als eerste:
#      chmod +x release/linux/build.sh && ./release/linux/build.sh
#  Resultaat: "Uranium" in deze map (plus dist/Uranium).
#
#  Pad-onafhankelijk: alles loopt via absolute paden, dus het maakt niet
#  uit vanwaar je het start. De repo-root wordt geverifieerd.
# =====================================================================
set -e

# --- Voer de repo-root uit het pad van dit script (release/linux) ---
SELF_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$SELF_DIR/../.."

echo
echo "  ÔÜø´©Å  Uranium ÔÇö Linux build"
echo "  -------------------------"
echo "  Repo-root: $ROOT"
echo

# --- Verifieer de repo-root (build.py moet daar zijn) ---
if [ ! -f "$ROOT/build.py" ]; then
    echo "  [fout] Kan de repo-root niet vinden. Expected build.py op: $ROOT"
    echo "         Zorg dat dit script in release/linux zit, binnen de repo."
    echo "         (Zoek in de repo naar het bestand build.py om de juiste map te vinden.)"
    exit 1
fi

PY=python3

# --- 1. Python controle ---
if ! command -v "$PY" >/dev/null 2>&1; then
    echo "  [fout] Python3 niet gevonden. Installeer Python 3.11+."
    exit 1
fi

# --- 2. Virtuele omgeving + afhankelijkheden (absoluut pad) ---
if [ ! -x "$ROOT/.venv/bin/python" ]; then
    echo "  [1/4] Virtuele omgeving aanmaken op: $ROOT/.venv"
    "$PY" -m venv "$ROOT/.venv"
fi
PY="$ROOT/.venv/bin/python"
echo "  [2/4] Afhankelijkheden installeren (incl. PyInstaller)..."
"$PY" -m pip install --quiet --upgrade pip
"$PY" -m pip install --quiet -r "$ROOT/requirements.txt" pyinstaller

# --- 3. Bouw het executable (absoluut pad) ---
echo "  [3/4] Bouw Uranium (Linux)..."
"$PY" "$ROOT/build.py" --linux

# --- 4. Kopieer het resultaat naar deze map ---
echo "  [4/4] Kopieer resultaat naar deze map..."
cp -f "$ROOT/dist/Uranium" "$SELF_DIR/Uranium"
chmod +x "$SELF_DIR/Uranium"

echo
echo "  ✅ Klaar! Draai in deze map:  ./Uranium"
