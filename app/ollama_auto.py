"""Automatisch Ollama-beheer: stille installatie + model-download.

De gebruiker hoeft niets te installeren: bij eerste start installeert de app
Ollama zelf (stil, zonder admin, geen venster) en downloadt het lokale model.
De gebruiker ziet enkel een status: "installeren…", "model downloaden…",
"klaar". Werkt op Windows en Linux; op Linux via het officiële
installscript (curl).
"""
import os
import shutil
import subprocess
import tempfile
import threading
import time

import requests

from .platform_compat import OS

INSTALL_TIMEOUT = 900   # 15 min
PULL_TIMEOUT = 3600     # 60 min (model ~3,3 GB)
DEFAULT_URL = "http://127.0.0.1:11434"
INSTALL_SCRIPT = "https://ollama.com/install.sh"

_state = {"busy": False, "msg": "idle", "installed": False, "running": False,
          "model": None}


def _is_win() -> bool:
    return OS == "win"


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
    return shutil.which("ollama") is not None or check_running()


def _ollama_exe() -> str:
    exe = shutil.which("ollama")
    if exe:
        return exe
    guess = os.path.expandvars(
        r"%LOCALAPPDATA%\Programs\Ollama\ollama.exe")
    return guess if os.path.exists(guess) else "ollama"


def _download_installer() -> str:
    exe = os.path.join(tempfile.gettempdir(), "OllamaSetup.exe")
    if os.path.exists(exe):
        return exe
    s = requests.Session()
    s.trust_env = False
    with s.get("https://ollama.com/download/OllamaSetup.exe",
               timeout=180, stream=True) as r:
        r.raise_for_status()
        with open(exe, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    return exe


def _install_linux(on_msg) -> bool:
    """Ollama installeren via het officiële installscript (curl | sh)."""
    on_msg("Ollama installeren op Linux… (eénmalig, ~1 GB)")
    proc = subprocess.run(
        ["bash", "-c",
         f"curl -fsSL {INSTALL_SCRIPT} | bash"],
        check=False, timeout=INSTALL_TIMEOUT,
    )
    if proc.returncode != 0:
        on_msg("Ollama-install op Linux mislukt (controleer internet/curl).")
        return False
    return check_running() or shutil.which("ollama") is not None


def install_ollama(on_msg) -> bool:
    """Stiltevolle installatie. Geen admin, geen venster."""
    if _is_win():
        on_msg("Ollama installeren… (eénmalig, ~2 GB, zonder entree)")
        exe = _download_installer()
        subprocess.run(
            [exe, "/VERYSILENT", "/NORESTART", "/SUPPRESSMSGBOXES"],
            check=False, timeout=INSTALL_TIMEOUT,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    else:
        if not _install_linux(on_msg):
            return False
    on_msg("Ollama geïnstalleerd. Starten…")
    subprocess.Popen(
        [_ollama_exe(), "serve"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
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
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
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
            _state["msg"] = "installeren"
        _state["installed"] = True
        if not check_running():
            subprocess.Popen(
                [_ollama_exe(), "serve"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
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
