"""Gerestylede tkinter-widgets: RoundedButton + rounded-panel achtergrond.

tkinter heeft geen native ronde hoeken, dus we tekenen een gevulde
rounded-rect op een Canvas en leggen een Label op top. Dit geeft moderne,
geronde knoppen (in plaats van de standaard vierkante tk.Button).
"""
import math
import tkinter as tk


def _rounded_rect_points(x1, y1, x2, y2, r, seg=12):
    """Punten (polygon) voor een cirkel met ronde hoeken, klokwijs."""
    if r <= 0:
        return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
    pts = []

    def arc(cx, cy, a0, a1):
        for i in range(seg + 1):
            a = math.radians(a0 + (a1 - a0) * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))

    arc(x1 + r, y1 + r, 180, 270)   # top-left
    pts.append((x2 - r, y1))         # top edge
    arc(x2 - r, y1 + r, 270, 360)   # top-right
    pts.append((x2, y2 - r))         # right edge
    arc(x2 - r, y2 - r, 0, 90)      # bottom-right
    pts.append((x1 + r, y2))         # bottom edge
    arc(x1 + r, y2 - r, 90, 180)    # bottom-left
    return pts


def _master_bg(master):
    try:
        return master.cget("bg")
    except Exception:
        return "#050607"


class RoundedButton:
    """Canvas-based knop met ronde hoeken + hover/press-effect."""

    def __init__(self, master, text, bg, fg, activebg,
                 radius=10, padx=14, pady=7, font=("Segoe UI", 11),
                 command=None, bg_master=None, hoverbg=None):
        self.bg_master = bg_master or _master_bg(master)
        self.text = text
        self.bg = bg
        self.fg = fg
        self.activebg = activebg
        self.hoverbg = hoverbg or bg
        self.radius = radius
        self.padx = padx
        self.pady = pady
        self.font = font
        self.command = command
        self._pressed = False
        self._hover = False
        self.canvas = tk.Canvas(master, bg=self.bg_master,
                                highlightthickness=0, bd=0, takefocus=0)
        self._label = tk.Label(self.canvas, text=text, bg=self.bg_master,
                               fg=fg, font=font)
        for ev, fn in [("<ButtonPress-1>", self._press),
                       ("<ButtonRelease-1>", self._release),
                       ("<Enter>", self._enter),
                       ("<Leave>", self._leave)]:
            self._label.bind(ev, fn)
        # Initial layout zodra de canvas gepackt is
        self._after = self.canvas.after(0, self._layout)

    def _layout(self):
        try:
            self.canvas.update_idletasks()
            bbox = self._label.bbox()
        except Exception:
            bbox = None
        if not bbox:
            self._after = self.canvas.after(40, self._layout)
            return
        w = (bbox[2] - bbox[0]) + 2 * self.padx
        h = (bbox[3] - bbox[1]) + 2 * self.pady
        self.canvas.config(width=w, height=h)
        self._label.place(x=self.padx, y=self.pady)
        self._draw()

    def _draw(self):
        self.canvas.delete("roundbtn")
        w = self.canvas.winfo_width() or 1
        h = self.canvas.winfo_height() or 1
        if self._pressed:
            col = self.activebg
        elif self._hover:
            col = self.hoverbg
        else:
            col = self.bg
        r = min(self.radius, h / 2)
        pts = _rounded_rect_points(0, 0, w, h, r)
        flat = []
        for p in pts:
            flat.extend(p)
        self.canvas.create_polygon(*flat, fill=col, outline="", tags="roundbtn")

    def _press(self, e):
        self._pressed = True
        self._draw()

    def _release(self, e):
        was = self._pressed
        self._pressed = False
        self._draw()
        if was and self.command:
            self.command()

    def _enter(self, e):
        self._hover = True
        self._draw()

    def _leave(self, e):
        self._hover = False
        self._draw()

    # Layout-methods koppelen aan de canvas
    def pack(self, **kw):
        self.canvas.pack(**kw)
        return self.canvas

    def grid(self, **kw):
        self.canvas.grid(**kw)
        return self.canvas

    def place(self, **kw):
        self.canvas.place(**kw)
        return self.canvas

    def configure(self, **kw):
        if "text" in kw:
            self.text = kw.pop("text")
            self._label.config(text=self.text)
            self._layout()
        if "state" in kw:
            st = kw.pop("state")
            if st == tk.DISABLED:
                self._label.config(state=tk.DISABLED)
                self._hover = False
            else:
                self._label.config(state=tk.NORMAL)
        if "bg" in kw:
            self.bg = kw.pop("bg")
            self._draw()
        if "fg" in kw:
            self.fg = kw.pop("fg")
            self._label.config(fg=self.fg)
        self.canvas.configure(**kw)

    config = configure
