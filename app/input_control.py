"""Muis/toetsenbord-injectie.

Echte invoer op Windows (pynput-win32) en Linux (pynput-X11); op andere
systemen (of bij fouten) een stub die de virtuele AI-cursor bijhoudt — zo
werkt de demo ook zonder injectie. De "jij hebt voorrang"-regel (risico R3):
als de fysieke muis meer dan 60px beweegt terwijl de AI stuurt, stopt de
agent.
"""
import sys
import threading

from .platform_compat import REAL_INPUT

STUB = not REAL_INPUT
_lock = threading.Lock()
_mouse = None
_kb = None
_virtual = (400, 300)
_last_injected = None
PRIOR_USER_PX = 60

try:
    if not STUB:
        from pynput.mouse import Button, Controller as MouseController
        from pynput.keyboard import Controller as KeyController
except Exception:
    STUB = True


def _controllers():
    global _mouse, _kb, STUB
    if STUB:
        return None, None
    try:
        if _mouse is None:
            _mouse = MouseController()
        if _kb is None:
            _kb = KeyController()
        return _mouse, _kb
    except Exception:
        STUB = True
        return None, None


def screen_size():
    """(w, h, origin_x, origin_y) — werkelijk scherm."""
    if STUB:
        return 1920, 1080, 0, 0
    try:
        if sys.platform == "win32":
            import ctypes

            u = ctypes.windll.user32
            ox, oy = u.GetSystemMetrics(76), u.GetSystemMetrics(77)
            w, h = u.GetSystemMetrics(78), u.GetSystemMetrics(79)
            if w <= 0 or h <= 0:
                w, h = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
                ox = oy = 0
            return int(w), int(h), int(ox), int(oy)
        # Linux: X11-rootvenster-geometrie
        from pynput import mouse  # noqa: F401
        import subprocess

        out = subprocess.run(
            ["xdpyinfo"], capture_output=True, text=True, timeout=5
        )
        w = h = 0
        for line in out.stdout.splitlines():
            if line.startswith("dimensions:"):
                parts = line.split()
                if len(parts) >= 2 and "x" in parts[1]:
                    w, h = (int(x) for x in parts[1].split("x")[:2])
        if w <= 0 or h <= 0:
            w, h = 1920, 1080
        return int(w), int(h), 0, 0
    except Exception:
        return 1920, 1080, 0, 0


def position():
    global _virtual
    if STUB:
        with _lock:
            return _virtual
    m, _ = _controllers()
    if m is None:
        with _lock:
            return _virtual
    try:
        p = m.position
        return (int(p[0]), int(p[1]))
    except Exception:
        with _lock:
            return _virtual


def user_moved():
    """True als de fysieke muis duidelijk afwijkt van wat de AI zette (R3)."""
    global _last_injected
    if STUB or _last_injected is None:
        return False
    x, y = position()
    lx, ly = _last_injected
    return abs(x - lx) > PRIOR_USER_PX or abs(y - ly) > PRIOR_USER_PX


def move_to(x: int, y: int) -> None:
    global _virtual, _last_injected
    w, h, ox, oy = screen_size()
    x = max(0, min(int(x), w - 1))
    y = max(0, min(int(y), h - 1))
    if STUB:
        with _lock:
            _virtual = (x, y)
            _last_injected = _virtual
        return
    m, _ = _controllers()
    if m is None:
        with _lock:
            _virtual = (x, y)
        return
    m.position = (x, y)
    _last_injected = (x, y)


def click(button: str = "left") -> None:
    global _last_injected
    if STUB:
        with _lock:
            _last_injected = _virtual
        return
    m, _ = _controllers()
    if m is None:
        return
    from pynput.mouse import Button

    btn = Button.right if button == "right" else Button.middle if button == "middle" else Button.left
    m.click(btn, 1)
    _last_injected = position()


def type_text(text: str) -> None:
    if STUB:
        return
    _, k = _controllers()
    if k is None:
        return
    k.type(text)


def reset_injected() -> None:
    global _last_injected
    _last_injected = None
