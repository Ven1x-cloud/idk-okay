# ⚛️ Uranium — starten (twee mapjes)

Het is een **échte desktop-app** (pure Python/tkinter, géén website). De app
**regelt alles zelf bij eerste start** — je hoeft niks handmatig te installeren:
- maakt een **virtuele omgeving** (`.venv`) + installeert de afhankelijkheden,
- haalt **Ollama + het model** op (splash toont de progress),
- maakt een **bureaublad-shortcut** met het orb-icoon,
- start dan de GUI (laadscherm → 3-kolom-app).

## Wat je nodig hebt
- **Python 3.11+** (Windows: vink *Add to PATH* aan; Linux: `python3-tk`).
- **Internet** voor de eerste start (deps + Ollama + model).

## Windows
Open het mapje `windows/` en draai **als eerste**:
```bat
release\windows\build.bat
```
Het script zoekt zelf de repo-root en start `python uranium.py` — de app zet
de omgeving + Ollama + shortcut zelf op. Eerste start kan even duren.

## Linux (Mint / Ubuntu USB)
Open het mapje `linux/` en draai **als eerste**:
```bash
chmod +x release/linux/build.sh && ./release/linux/build.sh
```
Gelijkvloerig: zoekt de repo-root en start `python3 uranium.py`.

## Direct starten zonder launcher (alternatief)
- Windows: `python uranium.py` in de repo-root
- Linux: `python3 uranium.py` in de repo-root

## Waar de broncode zit
De launchers zoeken **omhoog** naar `uranium.py` (de repo-root). Je downloadt
de repo (ZIP van GitHub) en de mapjes blijven intact — de launcher vindt de app
zelf.
