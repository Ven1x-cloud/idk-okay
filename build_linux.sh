#!/usr/bin/env bash
# Bouw een staand Uranium-applicatiebestand voor Linux (één file, geen
# Python-installatie nodig). Draai op Linux Mint / Ubuntu:
#     chmod +x build_linux.sh && ./build_linux.sh
# Resultaat: dist/Uranium   → run: ./dist/Uranium
set -e
cd "$(dirname "$0")"

PY=python3
[ -x ".venv/bin/python" ] && PY=".venv/bin/python"

# 1. virtuele omgeving + afhankelijkheden
if [ ! -d ".venv" ]; then
    echo "⚛️  Maak virtuele omgeving…"
    $PY -m venv .venv
    PY=".venv/bin/python"
fi
echo "⚛️  Installeer afhankelijkheden…"
$PY -m pip install --quiet --upgrade pip
$PY -m pip install --quiet -r requirements.txt pyinstaller

# 2. bouw het eenvoudige executable
echo "⚛️  Bouw Uranium (Linux)…"
$PY build.py --linux

echo
echo "✅ Gereed: dist/Uranium"
echo "   Draai:  ./dist/Uranium"
echo "   (of dubbelklik het bestand in je bestandsbeheerder)"
