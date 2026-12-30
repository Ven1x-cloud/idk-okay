#!/usr/bin/env python3
"""Entry point voor de AI-muis app.

Opent een eigen app-venster (Edge/Chrome in app-modus: geen tabs, geen
adresbalk) en valt terug op een gewone browser als dat niet lukt.
"""
import os
import subprocess
import sys
import threading
import webbrowser

PORT = int(os.environ.get("PORT", "8765"))


def _open_window(url: str) -> None:
    """Zo app-achtig mogelijk venster openen, zonder extra dependencies."""
    if sys.platform.startswith("linux"):
        # Linux: proberen met xdg-open (open standaardbrowser)
        for cmd in (["xdg-open", url],):
            try:
                subprocess.Popen(cmd, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
                return
            except Exception:
                continue
    if sys.platform == "win32":
        candidates = [
            os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
            os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
            os.path.expandvars(r"%LocalAppData%\Microsoft\Edge\Application\msedge.exe"),
            os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
        ]
        for exe in candidates:
            if os.path.isfile(exe):
                try:
                    subprocess.Popen(
                        [exe, f"--app={url}", "--window-size=1280,820"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    return
                except Exception:
                    continue
    try:
        webbrowser.open(url)
    except Exception:
        pass


def main() -> None:
    if "--no-browser" not in sys.argv:
        # Eerst het laadscherm (hexagon + vloeistof); dat redirect zelf naar
        # de main app zodra de AI klaar is.
        threading.Timer(1.8, lambda: _open_window(f"http://127.0.0.1:{PORT}/loading")).start()
    from app.server import run

    run(PORT)


if __name__ == "__main__":
    main()
