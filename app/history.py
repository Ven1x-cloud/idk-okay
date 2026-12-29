"""Chatgeschiedenis voor de AI: de gesprekken opslaan en als context meegeven.

De AI krijgt zo zicht op wat er eerder in de chat is gezegd — ook na een
herstart van de app. Opslag in een eenvoudig JSON-bestand (data/), en
werkt voor zowel lokaal (Ollama) als cloud (Claude). Geen tool voor de AI
om zijn eigen geschiedenis te wijzigen: alleen de app zelf schrijft hierin.
"""
import json
import os
import threading
from pathlib import Path

# Opslag in een data-dir naast de app (buiten Git, zie .gitignore)
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
HISTORY_FILE = DATA_DIR / "chat_history.json"

# Maximaal aantal berichten in het geheugen/opslag (context-limiet)
MAX_MESSAGES = 40

_lock = threading.Lock()


def _load_raw() -> list:
    if not HISTORY_FILE.exists():
        return []
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return data
    except Exception:
        pass
    return []


def _save_raw(messages: list) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp = HISTORY_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(messages, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, HISTORY_FILE)


def load() -> list:
    """Alle opgeslagen berichten (oldest first), als [{role, content, ts}]."""
    with _lock:
        return _load_raw()[-MAX_MESSAGES:]


def append(role: str, content: str) -> None:
    """Voeg een bericht toe (user/assistant). Cap op MAX_MESSAGES."""
    content = (content or "").strip()
    if not content:
        return
    with _lock:
        messages = _load_raw()
        messages.append({"role": role, "content": content})
        if len(messages) > MAX_MESSAGES:
            messages = messages[-MAX_MESSAGES:]
        _save_raw(messages)


def clear() -> None:
    """Wis de volledige chatgeschiedenis."""
    with _lock:
        _save_raw([])
