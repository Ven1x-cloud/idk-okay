#!/usr/bin/env bash
# Uranium — Linux-starter (voor Linux Mint / Ubuntu USB).
# Start de app direct met Python (geen build nodig). Voor een staand
# executable gebruik: python build.py --linux
set -e
cd "$(dirname "$0")"

PY=python3
[ -x ".venv/bin/python" ] && PY=".venv/bin/python"

# Maak een venv als dat nog niet exists
if [ ! -d ".venv" ]; then
    echo "⚛️  Maak virtuele omgeving…"
    $PY -m venv .venv
    PY=".venv/bin/python"
fi

echo "⚛️  Installeer afhankelijkheden…"
$PY -m pip install --quiet --upgrade pip
$PY -m pip install --quiet -r requirements.txt

echo "⚛️  Start Uranium…"
# MOCK_LLM=1 gezet via omgevingsvariabele als je wilt testen zonder Ollama.
# Draai plain voor de échte AI (Ollama installeert zichzelf bij eerste start).
exec $PY run.py "$@"
