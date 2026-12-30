#!/usr/bin/env python3
"""Cross-platform build-script voor Uranium (PyInstaller).

Bouwt een staand executable (één file, geen Python-installatie nodig):
- Op Linux:     een ELF-binary  -> draai op Linux Mint / Ubuntu
- Op Windows:   een .exe        -> draai op de Windows-laptop

Gebruik:
    python build.py            # bouwt voor het huidige systeem
    python build.py --linux    # forceer Linux-build
    python build.py --windows  # forceer Windows-build

Let op: PyInstaller bouwt PLATFORM-SPECIFIEK. Je moet op Windows bouwen voor
een .exe, en op Linux bouwen voor een Linux-binary. Beide komen uit de
zelfde code-base (app/).
"""
import argparse
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENTRY = ROOT / "run.py"


def _pyinstaller_args(target: str) -> list:
    """PyInstaller-argumenten voor één bundel met statische assets."""
    static = ROOT / "app" / "static"
    sep = ";" if target == "windows" else ":"
    return [
        "--onefile",
        "--name", "Uranium",
        "--clean",
        "--noconfirm",
        "--console",            # toon de console (startup-logs, status)
        "--add-data", f"{static}{sep}app/static",
        # Belangrijke deps expliciet meenemen
        "--collect-submodules", "fastapi",
        "--hidden-import", "uvicorn.logging",
        "--hidden-import", "uvicorn.loops",
        "--hidden-import", "uvicorn.protocols",
        "--hidden-import", "uvicorn.lifespan",
        str(ENTRY),
    ]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--linux", action="store_true", help="forceer Linux-build")
    ap.add_argument("--windows", action="store_true", help="forceer Windows-build")
    args = ap.parse_args()

    current = platform.system().lower()
    if args.windows and current != "windows":
        print("❌ Kan een Windows-build niet op een niet-Windows systeem bouwen.")
        print("   Draai dit script op de Windows-laptop voor de .exe.")
        sys.exit(1)
    target = "windows" if (args.windows or current == "windows") else "linux"

    print(f"\n⚛️  Bouw Uranium voor {target}…")
    cmd = [sys.executable, "-m", "PyInstaller", *_pyinstaller_args(target)]
    print("   " + " ".join(cmd[:6]) + " …")
    code = subprocess.run(cmd, cwd=str(ROOT)).returncode
    if code != 0:
        print("❌ Build mislukt.")
        sys.exit(code)

    out = ROOT / "dist" / ("Uranium.exe" if target == "windows" else "Uranium")
    print(f"\n✅ Gereed: {out}")
    print(f"   Draai: {out}")


if __name__ == "__main__":
    main()
