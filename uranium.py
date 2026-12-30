#!/usr/bin/env python3
"""Uranium — startpunt met zelf-assemblage (bootstrap).

Eerste start (met systeem-Python):
  - maakt een virtuele omgeving (.venv),
  - installeert de afhankelijkheden,
  - maakt het orb-icoon + een bureaublad-shortcut,
  - en re-launcht zichzelf onder de venv-python.

Daarna start de tkinter-GUI (laadscherm → 3-kolom-app). Bij eerste start
checkt + installeert de GUI zelf Ollama + het model (splash toont progress).

Géén website, géén browser — pure Python/tkinter.
"""
import sys
from app import bootstrap


def _print(msg: str) -> None:
    print(f"[Uranium] {msg}", flush=True)


def main():
    # Eerste start: bouw de omgeving op en re-launch onder de venv-python.
    # (bootstrap eindigt het proces als een re-launch nodig is.)
    bootstrap.ensure_environment(_print)

    # Nu draaien we in de venv-python met alle afhankelijkheden.
    from app.config import MOCK
    import app.gui

    app.gui.run()


if __name__ == "__main__":
    main()
