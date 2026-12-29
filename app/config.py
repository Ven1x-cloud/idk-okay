"""Instellingen: laden/opslaan in settings.json (eigen bestand, AI-ongrijpbaar)."""
import json
import os
import threading
from pathlib import Path

SETTINGS_PATH = Path(__file__).resolve().parent.parent / "settings.json"

DEFAULTS = {
    "provider": "lokaal",  # "lokaal" (Ollama) of "claude" (cloud, optioneel)
    # Beste lokale keuze voor het besturen van apparaten op 8 GB RAM:
    # tool-calling + thinking + vision, met context ~3,6 GB.
    "model": "qwen3.5:4b",
    "ollama_url": "http://127.0.0.1:11434",
    "claude_model": "claude-sonnet-5",      # cloud: snel + slim
    "claude_api_key": "",                   # optioneel, uit de sidebar
    "claude_base_url": "https://api.anthropic.com",
    "apps_mode": "all",   # all | all_except_system | all_but_no_browser | all_except_browser_system | selected
    "selected_apps": [],  # bij apps_mode=selected: naamlijst van toegestemd apps
    "keep_alive": "5m",  # model uitladen bij inactiviteit -> RAM terug
    "cursor_name": "AI",
    "cursor_color": "#7c5cff",
    "switches": {
        "muis": "vraag",        # uit | vraag | aan
        "toetsenbord": "vraag",
        "bestanden": "uit",
        "shell": "uit",
        "internet": "uit",
        "apps": "uit",
    },
}

_lock = threading.Lock()
_settings: dict = dict(DEFAULTS)


def _merge(base: dict, extra: dict) -> dict:
    out = dict(base)
    for k, v in (extra or {}).items():
        if k in base and isinstance(base[k], dict) and isinstance(v, dict):
            out[k] = _merge(base[k], v)
        elif k in base:
            out[k] = v
    return out


def load_settings() -> dict:
    global _settings
    with _lock:
        if SETTINGS_PATH.exists():
            try:
                _settings = _merge(DEFAULTS, json.loads(SETTINGS_PATH.read_text("utf-8")))
            except Exception:
                _settings = dict(DEFAULTS)
        return _settings


def save_settings() -> None:
    with _lock:
        data = json.dumps(_settings, indent=2, ensure_ascii=False)
    # opslaan BUITEN de lock: update_settings neemt _lock en roept dit ook,
    # en threading.Lock is niet re-entrant -> deadlock.
    try:
        SETTINGS_PATH.write_text(data, "utf-8")
    except Exception:
        pass


def update_settings(patch: dict) -> dict:
    """Wijzig alleen toegestane sleutels (de AI krijgt dit nooit als tool)."""
    global _settings
    allowed_top = {"provider", "model", "ollama_url", "keep_alive", "cursor_name",
                   "cursor_color", "claude_model", "claude_api_key", "claude_base_url",
                   "apps_mode"}
    with _lock:
        for k, v in (patch or {}).items():
            if k in allowed_top and isinstance(v, (str, int)):
                _settings[k] = str(v)
            elif k == "selected_apps" and isinstance(v, list):
                _settings["selected_apps"] = [str(x) for x in v]
            elif k == "switches" and isinstance(v, dict):
                for cap, val in v.items():
                    if cap in _settings["switches"] and val in ("uit", "vraag", "aan"):
                        _settings["switches"][cap] = val
    save_settings()
    return _settings


MOCK = os.environ.get("MOCK_LLM", "0") == "1"
settings = load_settings()
