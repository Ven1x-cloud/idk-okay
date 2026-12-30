#!/usr/bin/env bash
# =====================================================================
#  Uranium — Linux build
#  Bouwt een staand Uranium-applicatiebestand.
#
#  Drie manieren om de repo te vinden:
#    1. Als argument:    ./build.sh "/pad/naar/repo"
#    2. Automatisch:     zoekt omhoog vanaf dit script
#    3. Interactief:     als dat faalt, vraagt hij het pad
#
#  Resultaat: "Uranium" in deze map (plus dist/Uranium).
# =====================================================================
set -e

echo
echo "  ÔÜø´©Å  Uranium ÔÇö Linux build"
echo "  -------------------------"

# --- 1. Repo-pad als argument ---
if [ -n "$1" ]; then
    ROOT="$1"
fi

# --- 2. Automatisch omhoog-zoeken ---
if [ -z "$ROOT" ] || [ ! -f "$ROOT/build.py" ]; then
    ROOT=""
    SELF_DIR="$(cd "$(dirname "$0")" && pwd)"
    CUR="$SELF_DIR"
    COUNT=0
    while [ "$COUNT" -lt 20 ]; do
        if [ -f "$CUR/build.py" ]; then
            ROOT="$CUR"
            break
        fi
        CUR="$CUR/.."
        COUNT=$((COUNT + 1))
    done
fi

# --- 3. Interactief: vraag het pad ---
if [ -z "$ROOT" ] || [ ! -f "$ROOT/build.py" ]; then
    echo
    echo "  [fout] build.py niet gevonden vanaf: $(dirname "$0")"
    echo
    echo "  Het script zoekt omhoog, maar vindt de repo niet. Geef het complete"
    echo "  pad naar de repo-root (de map waar build.py in zit) op."
    echo "  Voorbeeld: /home/jij/Downloads/idk-okay"
    echo
    read -r -p "Repo-pad: " ROOT
fi

if [ -z "$ROOT" ] || [ ! -f "$ROOT/build.py" ]; then
    echo
    echo "  [fout] Geen valide repo-pad. build.py moet in de repo-root zitten."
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

# --- 3. Bouw het executable ---
echo "  [3/4] Bouw Uranium (Linux)..."
"$PY" "$ROOT/build.py" --linux

# --- 4. Kopieer het resultaat naar deze map ---
echo "  [4/4] Kopieer resultaat naar deze map..."
cp -f "$ROOT/dist/Uranium" "$(dirname "$0")/Uranium"
chmod +x "$(dirname "$0")/Uranium"

echo
echo "  ✅ Klaar! Draai in deze map:  ./Uranium"
