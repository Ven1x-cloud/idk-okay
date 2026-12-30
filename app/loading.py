"""Laadscherm-status: orb + hexagon + stippen-logica.

De semantiek van wat de AI doet, gebonden aan de animatie:
- idle     -> stippen draaien zonder delay, hoek naar hoek in een cirkel
- loading  -> stippen draaien met stagger-delay (meer ruimte aan het begin
              van het rondje, minder aan het einde)
- thinking -> alle stippen naar het midden
- tool N   -> stippen naar hoek N
- error    -> stippen naar midden + hexagon trilt + rood
- ready    -> gereed

De GUI interpreteert deze toestand en teken de orb/hexagon/stippen.
"""
import threading

# Tool-naam -> hoeknummer (1..6).
TOOL_CORNER = {
    "mouse_move": 1,
    "mouse_click": 2,
    "type_text": 3,
    "get_screen_size": 4,
    "get_cursor_position": 5,
    "wait": 6,
    "notify": 1,
}

_state = {
    "mode": "boot",       # boot | loading | idle | thinking | tool | error | ready
    "tool": 0,            # 0 = midden, 1..6 = hoek
    "error": False,
    "error_msg": "",
    "message": "Opstarten…",
    "progress": 0,        # 0..100; 0 = indeterminate
    "busy": False,
}
_lock = threading.Lock()


def _set(**kw):
    with _lock:
        _state.update(kw)


def get():
    with _lock:
        return dict(_state)


def set_mode(mode, message=""):
    _set(mode=mode, message=message, error=False, error_msg="",
         busy=mode not in ("ready", "idle"))


def set_loading(message="Laden…"):
    _set(mode="loading", message=message, error=False, error_msg="", busy=True)


def set_idle():
    _set(mode="idle", tool=0, error=False, error_msg="", busy=False)


def set_thinking(message="De AI denkt…"):
    _set(mode="thinking", tool=0, error=False, error_msg="", message=message,
         busy=True)


def set_tool(tool_name):
    _set(mode="tool", tool=TOOL_CORNER.get(tool_name, 0), error=False,
         error_msg="", busy=True)


def set_answering():
    _set(mode="thinking", tool=0, error=False, error_msg="",
         message="De AI antwoordt…", busy=True)


def set_error(msg):
    _set(mode="error", tool=0, error=True, error_msg=str(msg)[:160], busy=False)


def set_progress(p):
    _set(progress=max(0, min(100, int(p))))


def set_ready(message="Klaar"):
    _set(mode="ready", tool=0, error=False, error_msg="",
         message=message, progress=100, busy=False)


def reset():
    with _lock:
        _state.update({"mode": "boot", "tool": 0, "error": False,
                       "error_msg": "", "message": "Opstarten…", "progress": 0,
                       "busy": False})


def is_ready():
    return get()["mode"] == "ready"
