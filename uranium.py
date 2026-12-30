#!/usr/bin/env python3
"""Uranium — entry point (tkinter desktop-app, géén website).

Start de pure-Python/tkinter GUI. Geen browser, geen web-server: de AI-agent
draait in een achtergrond-thread en de GUI communiceert direct via de Bridge.
Bij eerste start assembly de app zichzelf (Ollama + model) en toont het
hexagon-laadscherm (orb + stippen + laadbalk).
"""
import sys

# Mock-modus via omgevingsvariabele (testen zonder Ollama).
from app.config import MOCK  # noqa: E402  (lees MOCK vóór app-imports)


def main() -> None:
    from app.gui import run

    run()


if __name__ == "__main__":
    main()
