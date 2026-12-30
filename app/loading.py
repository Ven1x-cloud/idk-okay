"""Laadscherm-status: de hexagon-vloeistof-logica.

Beschrijft de toestand van het Uranium laadscherm. De vloeistof beweegt
naar een hoek van de 6-hoek als de AI een tool gebruikt, naar het midden
bij antwoorden, en naar het midden + error + trillen als er iets fout gaat.
De laadbalk + statustekst lopen hierop sync.

Tools → hoek (1..6), zoals de gebruiker bepaalde:
  tool 1 → hoek 1, tool 3 → hoek 3, …
"""
import threading

# Tool-naam → hoeknummer (1..6). Notify deelt hoek 1.
TOOL_CORNER = {
    "mouse_move": 1,
    "mouse_click": 2,
    "type_text": 3,
    "get_screen_size": 4,
    "get_cursor_position": 5,
    "wait": 6,
    "notify": 1,
}

# Fase-namen (Nederlands, als de gebruiker ze ziet).
PHASES = {
    "boot": "Opstarten…",
    "install": "Setting up for the first time",
    "ollama": "Ollama installeren…",
    "model": "Model downloaden…",
    "ready": "Klaar",
}

_state = {
    "phase": "boot",       # boot | install | ollama | model | ready
    "message": PHASES["boot"],
    "tool": 0,             # 0 = midden, 1..6 = hoek
    "error": False,
    "error_msg": "",
    "progress": 0,         # 0..100; 0 = indeterminate (shimmer)
    "busy": False,
}
_lock = threading.Lock()


def _set(**kw) -> None:
    with _lock:
        _state.update(kw)


def get() -> dict:
    with _lock:
        return dict(_state)


def set_phase(phase: str, message: str = "") -> None:
    _set(phase=phase, message=message or PHASES.get(phase, phase),
         error=False, error_msg="", busy=phase not in ("ready",))


def set_tool(tool_name: str) -> None:
    """Vloeistof naar de hoek van deze tool (0 als onbekend → midden)."""
    _set(tool=TOOL_CORNER.get(tool_name, 0), error=False, error_msg="")


def set_answering() -> None:
    """Vloeistof naar het midden (de AI antwoordt)."""
    _set(tool=0, error=False, error_msg="")


def set_error(msg: str) -> None:
    """Vloeistof naar midden + error + trillen + rood."""
    _set(tool=0, error=True, error_msg=str(msg)[:160], busy=False)


def set_progress(p: int) -> None:
    _set(progress=max(0, min(100, int(p))))


def set_ready() -> None:
    _set(phase="ready", message=PHASES["ready"], tool=0, error=False,
         error_msg="", progress=100, busy=False)


def reset() -> None:
    with _lock:
        _state.update({"phase": "boot", "message": PHASES["boot"], "tool": 0,
                       "error": False, "error_msg": "", "progress": 0,
                       "busy": False})


def is_ready() -> bool:
    return get()["phase"] == "ready"
