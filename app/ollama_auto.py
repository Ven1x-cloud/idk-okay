"""Automatisch Ollama-beheer: stille installatie + model-download.

De gebruiker hoeft niets te installeren: bij eerste start installeert de app
Ollama zelf (stil, zonder admin, geen venster) en downloadt het lokale model.
De gebruiker ziet enkel een status: "installeren…", "model downloaden…", "klaar".
"""
import os
import shutil
import subprocess
import tempfile
import threading
import time

import requests

INSTALLER_URL = "https://ollama.com/download/OllamaSetup.exe"
INSTALL_TIMEOUT = 900   # 15 min (installer ~2 GB)
PULL_TIMEOUT = 3600     # 60 min (model ~3,3 GB)
DEFAULT_URL = "http://127.0.0.1:11434"

_state = {"busy": False, "msg": "idle", "installed": False, "running": False,
          "model": None}


def _is_win() -> bool:
    return os.name == "nt"


def check_running(url: str = DEFAULT_URL, timeout: float = 3) -> bool:
    try:
        s = requests.Session()
        s.trust_env = False
        s.get(url.rstrip("/") + "/api/tags", timeout=timeout)
        return True
    except Exception:
        return False


def installed() -> bool:
    if _is_win():
        return shutil.which("ollama") is not None
    return check_running()


def _ollama_exe() -> str:
    exe = shutil.which("ollama")
    if exe:
        return exe
    # Per-user installeraad: %LOCALAPPDATA%\Programs\Ollama\ollama.exe
    guess = os.path.expandvars(
        r"%LOCALAPPDATA%\Programs\Ollama\ollama.exe")
    return guess if os.path.exists(guess) else "ollama"


def _download_installer() -> str:
    exe = os.path.join(tempfile.gettempdir(), "OllamaSetup.exe")
    if os.path.exists(exe):
        return exe
    s = requests.Session()
    s.trust_env = False
    with s.get(INSTALLER_URL, timeout=180, stream=True) as r:
        r.raise_for_status()
        with open(exe, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    return exe


def install_ollama(on_msg) -> bool:
    """Stiltevolle installatie (Inno Setup-flags). Geen admin, geen venster."""
    if not _is_win():
        on_msg("Auto-install works alleen op Windows (je gebruikt nu een andere OS).")
        return False
    on_msg("Ollama installeren… (eénmalig, ~2 GB, zonder entree)")
    exe = _download_installer()
    subprocess.run(
        [exe, "/VERYSILENT", "/NORESTART", "/SUPPRESSMSGBOXES"],
        check=False, timeout=INSTALL_TIMEOUT,
        creationflags=subprocess.CREATE_NO_WINDOW if _is_win() else 0,
    )
    # PATH van nieuwe shells is niet direct actief — gebruik het volledige pad
    on_msg("Ollama geïnstalleerd. Starten…")
    subprocess.Popen(
        [_ollama_exe(), "serve"],
        creationflags=subprocess.CREATE_NO_WINDOW if _is_win() else 0,
    )
    # Wacht op de server
    for _ in range(60):
        if check_running():
            return True
        time.sleep(1)
    return check_running()


def pull_model(model: str, on_msg) -> bool:
    exe = _ollama_exe()
    on_msg(f"Model {model} downloaden… (~3,3 GB, éénmalig)")
    proc = subprocess.run(
        [exe, "pull", model],
        check=False, timeout=PULL_TIMEOUT,
        creationflags=subprocess.CREATE_NO_WINDOW if _is_win() else 0,
    )
    if proc.returncode != 0:
        on_msg(f"Model-download faalde voor {model}.")
        return False
    on_msg("Model klaar — de app is nu offline-klaar.")
    return True


def ensure(model: str, on_msg) -> bool:
    """Volledige zelf-installatie: Ollama + model, alleen als nodig."""
    if _state["busy"]:
        return False
    _state["busy"] = True
    try:
        if not check_running():
            if not installed():
                if not install_ollama(on_msg):
                    _state["msg"] = "install-mislukt"
                    return False
            elif not _is_win():
                _state["msg"] = "installeren"
        _state["installed"] = True
        if not check_running():
            if not _is_win():
                _state["msg"] = "niet ondersteund"
                return False
            subprocess.Popen(
                [_ollama_exe(), "serve"],
                creationflags=subprocess.CREATE_NO_WINDOW if _is_win() else 0,
            )
            for _ in range(60):
                if check_running():
                    break
                time.sleep(1)
        if not pull_model(model, on_msg):
            return False
        _state["running"] = check_running()
        _state["model"] = model
        _state["msg"] = "klaar"
        return True
    finally:
        _state["busy"] = False


def state() -> dict:
    return dict(_state)
