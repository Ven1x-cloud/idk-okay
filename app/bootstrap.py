"""Zelf-assemblage (bootstrap): de app regelt alles zelf bij eerste start.

Stappen (allemaal automatisch, geen separaat install-stuk nodig):
  1. Maak een virtuele omgeving (.venv) als dat nog niet bestaat.
  2. Installeer de afhankelijkheden (requirements.txt) daarin.
  3. Re-launch onder de venv-python (zodat de GUI draait in de juiste env).
  4. Maak het orb-icoon + een bureaublad-shortcut (Uranium.lnk / .desktop).
  5. Ollama + model worden door de GUI zelf beheerd (splash toont progress).

De gebruiker hoeft alleen Python te hebben en `python uranium.py` te draaien
(of het launchertje in de release-map). Niets handmatig installeren.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENV = ROOT / ".venv"
REQ = ROOT / "requirements.txt"
APP = ROOT / "uranium.py"


def _venv_python() -> Path:
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def _running_in_venv() -> bool:
    try:
        return Path(sys.executable).resolve() == _venv_python().resolve()
    except Exception:
        return False


def _create_venv(on_msg) -> None:
    on_msg("Virtuele omgeving maken…")
    subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)


def _install_deps(on_msg) -> None:
    on_msg("Afhankelijkheden installeren…")
    py = str(_venv_python())
    subprocess.run([py, "-m", "pip", "install", "--quiet", "--upgrade", "pip"],
                   check=True)
    subprocess.run([py, "-m", "pip", "install", "--quiet", "-r", str(REQ)],
                   check=True)


def _relaunch() -> None:
    """Start uranium.py onder de venv-python en eindig dit launcher-proces."""
    on_msg("Starten…")
    subprocess.Popen([str(_venv_python()), str(APP)], cwd=str(ROOT))
    sys.exit(0)


def _desktop_dir() -> Path:
    d = Path.home() / "Desktop"
    try:
        d.mkdir(parents=True, exist_ok=True)
    except Exception:
        d = Path.home()
    return d


def _make_shortcut(on_msg) -> None:
    """Maak een bureaublad-shortcut met het orb-icoon."""
    from . import icon as icon_mod
    ico = icon_mod.ensure_icon(ROOT, os.name)
    on_msg("Bureaublad-shortcut maken…")
    py = str(_venv_python())

    if os.name == "nt":
        lnk = _desktop_dir() / "Uranium.lnk"
        if not lnk.exists():
            ps = (
                "$s = (New-Object -ComObject WScript.Shell)"
                ".CreateShortcut(r'%s');"
                "$s.TargetPath = r'%s'; $s.Arguments = r'%s';"
                "$s.IconLocation = r'%s'; $s.Save()"
            ) % (lnk, py, str(APP), ico)
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        de = _desktop_dir() / "Uranium.desktop"
        if not de.exists():
            de.write_text(
                "[Desktop Entry]\nType=Application\nName=Uranium\n"
                f"Exec={py} {APP}\nIcon={ico}\nTerminal=false\n")
            try:
                os.chmod(de, 0o755)
            except Exception:
                pass


def ensure_environment(on_msg) -> bool:
    """Zorg dat .venv + afhankelijkheden + shortcut er zijn; re-launch onder venv.

    Returns True als al in de venv (geen re-launch nodig).
    """
    if _running_in_venv():
        _make_shortcut(on_msg)
        return True
    # Eerste start (of niet in venv): bouw de omgeving op
    if not _venv_python().exists():
        _create_venv(on_msg)
    _install_deps(on_msg)
    _make_shortcut(on_msg)
    _relaunch()  # eindigt dit proces; de GUI start onder de venv-python
    return True  # onbruikbaar (proces eindigt), maar voor de flow
