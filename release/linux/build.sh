#!/usr/bin/env bash
# ==================================================================
#  Uranium — launcher (Linux)
#
#  Haalt ZELF de juiste branch van GitHub op (via Git), dan start de app.
#  De app regelt verder alles: venv, afhankelijkheden, Ollama, model,
#  bureaublad-icoon/shortcut, en start dan de tkinter-GUI.
#
#  Je hoeft alleen Python 3.11+ en Git te hebben. Draai dit script —
#  het klont de juiste branch en start de app.
#
#  Argumenten (allemaal optioneel):
#    ./build.sh [branch] [repo-url] [werkmap]
#    voorbeeld:  ./build.sh
#                ./build.sh arena/4bf0ae79-idk-okay
# ==================================================================
set -u

# --- Configuratie (defaults, overridbaar via argumenten) ---
BRANCH="${1:-arena/4bf0ae79-idk-okay}"
REPO_URL="${2:-https://github.com/Ven1x-cloud/idk-okay.git}"
WORK="${3:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/uranium-build}"

echo
echo "  ÔÜø´©Å  Uranium — starten"
echo "  --------------------------------------------------"
echo "  Repo:     $REPO_URL"
echo "  Branch:   $BRANCH"
echo "  Werkmap:  $WORK"
echo

# --- 1. Git controle ---
if ! command -v git >/dev/null 2>&1; then
    echo "  [fout] Git niet gevonden. Installeer Git."
    exit 1
fi

# --- 2. Clone of update de juiste branch ---
if [ -d "$WORK/.git" ]; then
    echo "  [1/3] Repo aanwezig — updaten van GitHub..."
    git -C "$WORK" fetch origin "$BRANCH"
    git -C "$WORK" checkout "$BRANCH" 2>/dev/null || git -C "$WORK" checkout -b "$BRANCH" "origin/$BRANCH"
    git -C "$WORK" pull origin "$BRANCH"
else
    echo "  [1/3] Clone de juiste branch van GitHub..."
    git clone --branch "$BRANCH" "$REPO_URL" "$WORK"
fi

# --- 3. Python controle ---
PY=""
for c in python3 python; do
    if command -v "$c" >/dev/null 2>&1; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
    echo "  [fout] Python niet gevonden. Installeer Python 3.11+."
    exit 1
fi

echo "  [2/3] App starten — regelt zelf de omgeving (venv + Ollama)..."
echo "  [3/3] Eerste start kan even duren. Een icoontje verschijnt op het bureaublad."
echo

# --- 4. Start de app (bootstrap regelt venv + deps + Ollama + shortcut) ---
cd "$WORK" || exit 1
"$PY" uranium.py

echo
echo "  (App eindigde — sluit het venster als je klaar bent.)"
