# ⚛️ Uranium — bouw de applicatie (twee mapjes)

Het is een **échte desktop-app** (pure Python/tkinter, géén website). De
`.exe` opent **geen terminal-venster** en de app **assembly zichzelf bij eerste
start** (Ollama + model) met het hexagon-laadscherm.

GitHub kan de binary niet zelf maken (PyInstaller draait lokaal), dus **bouw
je de binary op je eigen machine** met het startscript in deze map. Er zijn
**twee aparte mapjes** — één voor Windows, één voor Linux — en **het eerste
bestand in chaque map is het build-script**. Het script **halen de repo zelf
van GitHub** (via Git) — je geeft geen pad meer op.

## Windows
Open het mapje `windows/` en draai **als eerste**:
```bat
release\windows\build.bat
```
Het script cloned de repo van GitHub, maakt een venv, installeert alles
(incl. PyInstaller), bouwt de app en legt **`Uranium.exe`** in hetzelfde mapje.
Draai dat dan: `Uranium.exe`.

## Linux (Mint / Ubuntu USB)
Open het mapje `linux/` en draai **als eerste**:
```bash
chmod +x release/linux/build.sh && ./release/linux/build.sh
```
Het script cloned de repo, maakt een venv, installeert alles, bouwt de app en
legt **`Uranium`** in hetzelfde mapje. Draai dat dan: `./Uranium`.

## Wat je nodig hebt
- **Git** (het script haalt de repo van GitHub) + **GitHub-auth** als de repo
  privé is.
- **Python 3.11+** (Windows: vink *Add to PATH* aan) + internet voor de
  eerste installatie.
- **Linux:** Python 3.11+ met tkinter (`python3-tk`).

## Direct starten zonder te bouwen (alternatief)
- Windows: `python uranium.py` in de repo-root
- Linux: `python3 uranium.py` in de repo-root
De app start dan direct met Python (échte tkinter-desktop-app, geen staand
executable, maar snel voor testen).
