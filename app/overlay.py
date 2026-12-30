"""AI-cursor-overlay: een eigen venster met gekleurde cursor + naamlabel.

- Windows: doorzichtig, klik-doorloos, always-on-top venster over het hele
  scherm (de échte overlay-cursor in alle apps).
- elders (Linux/macOS/headless): geen native venster — de web-UI tekent een
  virtuele cursor. De overlay-logica blijft wel beschikbaar voor toekomstige
  Linux-overlays (Wayland/compositor).
"""
import threading
import time

from . import input_control
from .config import settings
from .platform_compat import NATIVE_OVERLAY, has_display

_state = {"x": 400, "y": 300, "status": ""}
_thread = None


def set_pos(x: int, y: int) -> None:
    _state["x"], _state["y"] = x, y


def set_status(text: str) -> None:
    """Korte status onder de naam: denkt / beweegt / typt / wacht…"""
    _state["status"] = str(text or "")[:24]


def _loop() -> None:
    try:
        import tkinter as tk
    except Exception:
        return
    try:
        root = tk.Tk()
    except Exception:
        return
    try:
        root.withdraw()
        root.update()
        # Grootte = WERKgebied (scherm minus taakbalk), zodat de taakbalk
        # niet wordt weggedrukt door het always-on-top vol-scherm-venster.
        sw, sh, ox, oy = root.winfo_screenwidth(), root.winfo_screenheight(), 0, 0
        if NATIVE_OVERLAY:
            try:
                import ctypes
                from ctypes import wintypes

                SPI_GETWORKAREA = 0x0030
                area = wintypes.RECT()
                if ctypes.windll.user32.SystemParametersInfoW(
                        SPI_GETWORKAREA, 0, ctypes.byref(area), 0):
                    w, h = area.right - area.left, area.bottom - area.top
                    if w > 0 and h > 0:
                        sw, sh, ox, oy = w, h, area.left, area.top
            except Exception:
                pass
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        MAGENTA = "#ff00ff"
        if NATIVE_OVERLAY:
            try:
                root.attributes("-transparentcolor", MAGENTA)
            except Exception:
                pass
        root.geometry(f"{sw}x{sh}+{ox}+{oy}")
        root.configure(bg=MAGENTA)
        canvas = tk.Canvas(root, width=sw, height=sh, bg=MAGENTA,
                           highlightthickness=0, bd=0)
        canvas.pack()

        # klik-doorloos maken (WS_EX_TRANSPARENT | WS_EX_LAYERED)
        if NATIVE_OVERLAY:
            try:
                import ctypes

                hwnd = ctypes.windll.user32.GetParent(root.winfo_id()) or root.winfo_id()
                GWL_EXSTYLE = -20
                style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                ctypes.windll.user32.SetWindowLongW(
                    hwnd, GWL_EXSTYLE, style | 0x20 | 0x80000
                )
                ctypes.windll.user32.SetWindowPos(
                    hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002
                )
            except Exception:
                pass

        root.deiconify()

        def tick():
            color = settings.get("cursor_color", "#7c5cff")
            name = settings.get("cursor_name", "AI")
            status = _state.get("status", "")
            x, y = _state["x"], _state["y"]
            canvas.delete("all")
            # pijl (eigen muis)
            pts = [x, y, x, y + 22, x + 5, y + 17, x + 9, y + 26,
                   x + 13, y + 24, x + 9, y + 15, x + 16, y + 15]
            canvas.create_polygon(pts, fill=color, outline="#111111", width=1)
            # naamlabel (+ status eronder)
            label = name + (f"  ·  {status}" if status else "")
            tw = max(34, 8 * len(label) + 14)
            lx, ly = x + 18, y + 22
            canvas.create_rectangle(lx, ly, lx + tw, ly + 20,
                                    fill=color, outline="#111111", width=1)
            canvas.create_text(lx + tw / 2, ly + 10, text=label,
                               fill="#ffffff", font=("Segoe UI", 10, "bold"))
            root.after(33, tick)

        tick()
        root.mainloop()
    except Exception:
        pass


def start() -> None:
    """Start de overlay in een eigen thread (nooit blokkerend)."""
    global _thread
    # Native (transparante, click-through) overlay is Windows-only; op
    # Linux/headless tekent de web-UI de cursor.
    if not (NATIVE_OVERLAY or has_display()):
        return
    # Start op de échte muispositie (niet op een vaste startpositie)
    try:
        x, y = input_control.position()
        if x or y:
            _state["x"], _state["y"] = x, y
    except Exception:
        pass
    _thread = threading.Thread(target=_loop, daemon=True, name="ai-cursor-overlay")
    _thread.start()


def is_running() -> bool:
    """True als de desktop-overlay actief is (dan niet ook de in-page cursor tonen)."""
    return _thread is not None and _thread.is_alive()
