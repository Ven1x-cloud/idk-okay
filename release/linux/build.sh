#!/usr/bin/env bash
# =====================================================================
#  Uranium — Linux build (eerste bestand in deze map)
#  Bouwt een staand Uranium-applicatiebestand. Draai dit als eerste:
#      chmod +x release/linux/build.sh && ./release/linux/build.sh
#  Resultaat: "Uranium" in deze map (plus dist/Uranium).
#
#  Robuust: zoekt OMHOOG in de mapstructuur tot build.py gevonden is.
#  Dus het maakt niet uit waar je de repo hebt uitgepakt.
# =====================================================================
set -e

# --- Zoek omhoog naar de repo-root (waar build.py zit) ---
SELF_DIR="$(cd "$(dirname "$0")" && pwd)"
CUR="$SELF_DIR"
COUNT=0
ROOT=""

while [ "$COUNT" -lt 20 ]; do
    if [ -f "$CUR/build.py" ]; then
        ROOT="$CUR"
        break
    fi
    CUR="$CUR/.."
    COUNT=$((COUNT + 1))
done

echo
echo "  ÔÜø´©Å  Uranium ÔÇö Linux build"
echo "  -------------------------"

if [ -z "$ROOT" ]; then
    echo "  [fout] build.py niet gevonden vanaf: $SELF_DIR"
    echo "         Het script zoekt 20 niveaus omhoog — controleer waar je de"
    echo "         repo hebt uitgepakt. build.py moet in de repo-root zitten."
    exit 1
fi

echo "  Repo-root: $ROOT"
echo

# --- 1. Python controle ---
PY=python3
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
