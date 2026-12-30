"""Platform-compatibiliteitslaag.

Centraliseert de OS-specifieke stukken (OS-detectie, overlay-ondersteuning,
Ollama-installatie-strategie, cursor-injectie) zodat de rest van de app
platform-onafhankelijk blijft. De AI-begrip en de server zijn OS-neutrale
Python; alleen dit module weet waar het draait.
"""
import os
import sys

OS = "win" if sys.platform.startswith("win") else "linux" if sys.platform.startswith("linux") else "mac" if sys.platform == "darwin" else "other"

# Of er een échte desktop-overlay-cursor kan worden getekend (click-through,
# transparant, always-on-top). Dit is Windows-only — tkinter op Linux kent
# geen transparant-click-through venster, dus daar valt de app veilig
# terug op de in-web-UI-cursor.
NATIVE_OVERLAY = OS == "win"

# Of échte muis/toetsenbord-injectie mogelijk is. Op Windows (pynput-win32)
# en Linux (pynput-X11) ja; op macOS/headless valt het terug op de virtuele
# cursor.
REAL_INPUT = OS in ("win", "linux")


def has_display() -> bool:
    """True als er een grafische sessie is (X11 op Linux)."""
    if OS != "linux":
        return True
    return bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
