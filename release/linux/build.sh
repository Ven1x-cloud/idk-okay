#!/usr/bin/env bash
# =====================================================================
#  Uranium — Linux build (eerste bestand in deze map)
#  Bouwt een staand Uranium-applicatiebestand. Draai dit als eerste:
#      chmod +x release/linux/build.sh && ./release/linux/build.sh
#  Resultaat: "Uranium" in deze map (plus dist/Uranium).
# =====================================================================
set -e
cd "$(dirname "$0")/../.."

echo
echo "  ⚛️  Uranium — Linux build"
echo "  -------------------------"

PY=python3

# 1. Python controle
if ! command -v "$PY" >/dev/null 2>&1; then
    echo "  [fout] Python3 niet gevonden. Installeer Python 3.11+."
    exit 1
fi

# 2. Virtuele omgeving + afhankelijkheden
if [ ! -d ".venv" ]; then
    echo "  [1/4] Virtuele omgeving aanmaken..."
    "$PY" -m venv .venv
fi
PY=".venv/bin/python"
echo "  [2/4] Afhankelijkheden installeren (incl. PyInstaller)..."
"$PY" -m pip install --quiet --upgrade pip
"$PY" -m pip install --quiet -r requirements.txt pyinstaller

# 3. Bouw het executable
echo "  [3/4] Bouw Uranium (Linux)..."
"$PY" build.py --linux

# 4. Kopieer het resultaat naar deze map
echo "  [4/4] Kopieer resultaat naar deze map..."
cp -f "dist/Uranium" "$(dirname "$0")/Uranium"
chmod +x "$(dirname "$0")/Uranium"

echo
echo "  ✅ Klaar! Draai in deze map:  ./Uranium"
