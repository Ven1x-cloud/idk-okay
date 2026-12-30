#!/usr/bin/env bash
# =====================================================================
#  Uranium — Linux build (haalt de repo zelf van GitHub via Git)
#
#  Geef je Git-authenticatie al goed (github.com). Het script:
#    1. Clone/update de repo van GitHub naar een werkmap
#    2. Checkt out de juiste branch
#    3. Bouwt Uranium
#    4. Legt Uranium in deze map
#
#  Argumenten (allemaal optioneel):
#    ./build.sh [branch] [repo-url] [werkmap]
# =====================================================================
set -e

# --- Configuratie (defaults, overridbaar via argumenten) ---
BRANCH="${1:-arena/4bf0ae79-idk-okay}"
REPO_URL="${2:-https://github.com/Ven1x-cloud/idk-okay.git}"
WORK="${3:-$(cd "$(dirname "$0")" && pwd)/uranium-build}"
SELF_DIR="$(cd "$(dirname "$0")" && pwd)"

echo
echo "  ÔÜø´©Å  Uranium ÔÇö Linux build"
echo "  -------------------------"
echo "  Repo:     $REPO_URL"
echo "  Branch:   $BRANCH"
echo "  Werkmap:  $WORK"
echo

# --- 1. Git controle ---
if ! command -v git >/dev/null 2>&1; then
    echo "  [fout] Git niet gevonden. Installeer Git."
    exit 1
fi

# --- 2. Clone of update de repo ---
if [ -d "$WORK/.git" ]; then
    echo "  [1/5] Repo aanwezig — updaten van GitHub..."
    git -C "$WORK" fetch origin "$BRANCH"
    git -C "$WORK" checkout "$BRANCH" 2>/dev/null || git -C "$WORK" checkout -b "$BRANCH" "origin/$BRANCH"
    git -C "$WORK" pull origin "$BRANCH"
else
    echo "  [1/5] Clone de repo van GitHub..."
    git clone --branch "$BRANCH" "$REPO_URL" "$WORK"
fi

ROOT="$WORK"

# --- 3. Python controle ---
PY=python3
if ! command -v "$PY" >/dev/null 2>&1; then
    echo "  [fout] Python3 niet gevonden. Installeer Python 3.11+."
    exit 1
fi

# --- 4. Virtuele omgeving + afhankelijkheden (absoluut pad) ---
if [ ! -x "$ROOT/.venv/bin/python" ]; then
    echo "  [2/5] Virtuele omgeving aanmaken op: $ROOT/.venv"
    "$PY" -m venv "$ROOT/.venv"
fi
PY="$ROOT/.venv/bin/python"
echo "  [3/5] Afhankelijkheden installeren (incl. PyInstaller)..."
"$PY" -m pip install --quiet --upgrade pip
"$PY" -m pip install --quiet -r "$ROOT/requirements.txt" pyinstaller

# --- 5. Bouw het executable ---
echo "  [4/5] Bouw Uranium (Linux)..."
"$PY" "$ROOT/build.py" --linux

# --- 6. Kopieer het resultaat naar deze map ---
echo "  [5/5] Kopieer resultaat naar deze map..."
cp -f "$ROOT/dist/Uranium" "$SELF_DIR/Uranium"
chmod +x "$SELF_DIR/Uranium"

echo
echo "  ✅ Klaar! Draai in deze map:  ./Uranium"
