# ⚛️ Uranium — bouw de applicatie (twee mapjes)

GitHub kan de `.exe` niet zelf maken (PyInstaller draait lokaal), dus **bouw
je de binary op je eigen machine** met het startscript in deze map. Er zijn
**twee aparte mapjes** — één voor Windows, één voor Linux — en **het eerste
bestand in chaque map is het build-script**.

## Windows
Open het mapje `windows/` en draai **als eerste**:
```bat
release\windows\build.bat
```
Dit maakt een venv, installeert alles (incl. PyInstaller), bouwt de app en
legt **`Uranium.exe`** in hetzelfde mapje. Draai dat dan: `Uranium.exe`.

## Linux (Mint / Ubuntu USB)
Open het mapje `linux/` en draai **als eerste**:
```bash
chmod +x release/linux/build.sh && ./release/linux/build.sh
```
Dit maakt een venv, installeert alles, bouwt de app en legt **`Uranium`** in
hetzelfde mapje. Draai dat dan: `./Uranium`.

## Wat je nodig hebt
- **Windows:** Python 3.11+ (https://python.org, vink *Add to PATH* aan) +
  internet voor de eerste installatie.
- **Linux:** Python 3.11+ en internet voor de eerste installatie.

## Waar de broncode zit
Beide scripts gaan **twee mapjes omhoog** naar de repo-root (waar `run.py`,
`app/`, `requirements.txt` en `build.py` zitten) en bouwen daarvandaan. Je
downloadt de repo (ZIP van GitHub), en de mapjes blijven intact.

## Direct starten zonder te bouwen (alternatief)
- Windows: `run.bat` in de repo-root
- Linux: `./run.sh` in de repo-root
De app start dan direct met Python (geen staand executable, maar snel voor
testen).
