"""Hexagon + stippen: het laadscherm-animatie-component (tkinter-canvas).

- Hexagon: 6 hoek-PUNTEN verbonden door grijze lijnen.
- Stippen: de bewegende dots (vroeger de 'vloeistof').
- Animatie-logica:
    idle    -> stippen draaien zonder delay, hoek naar hoek (gelijkmatig)
    loading -> stippen draaien met stagger-delay (meer ruimte aan het
              begin van het rondje, minder aan het einde = bunching)
    thinking-> alle stippen naar het midden
    tool N  -> stippen naar hoek N
    error   -> stippen naar midden + hexagon trilt + rood

De per-stip 'delay' zit in een pauze na het voltooien van een rondje:
stippen met een langere pauze lopen achter, zodat ze bij het einde van het
rondje samenkomen (bunching) en bij het begin uit elkaar staan.
"""
import math
import random


def _hex_corners(cx, cy, r):
    """6 hoekpunten van een puntop-hexagon (hoeken -90..210 graden)."""
    pts = []
    for i in range(6):
        ang = math.radians(-90 + i * 60)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


class HexDots:
    def __init__(self, canvas, cx=0, cy=0, r=70, n_dots=6,
                 dot_color="#ffd24a", line_color="#6b717c",
                 point_color="#9aa78c", error_color="#ff5c7a"):
        self.canvas = canvas
        self.cx = cx
        self.cy = cy
        self.r = r
        self.n = n_dots
        self.dot_color = dot_color
        self.line_color = line_color
        self.point_color = point_color
        self.error_color = error_color
        self.mode = "loading"
        self.tool = 0
        self.error = False
        self.t = 0.0
        # per-stip: hoek + pauze-logica
        self.angles = [0.0] * n_dots
        self.paused = [False] * n_dots
        self.pause_left = [0.0] * n_dots
        self.pause_i = [0.0] * n_dots  # stagger-delay per stip
        self.speed = 2 * math.pi / 1.6  # voltooid rondje in 1.6s
        self.shake = 0.0
        self._init_pauses()

    def _init_pauses(self):
        # Stagger-delay: stip i neemt i*stap seconden pauze na een rondje.
        # Bij 'loading' actief; bij 'idle' 0 (geen delay).
        self.pause_i = [i * 0.12 for i in range(self.n)]

    def set_geometry(self, cx, cy, r):
        self.cx, self.cy, self.r = cx, cy, r

    def set_state(self, mode, tool=0, error=False):
        self.mode = mode
        self.tool = tool
        self.error = error
        # Zet de stagger-delay: alleen bij 'loading'.
        for i in range(self.n):
            self.pause_i[i] = (i * 0.12) if mode == "loading" else 0.0
        if error:
            self.shake = 1.0

    def step(self, dt):
        self.t += dt
        if self.shake > 0:
            self.shake = max(0.0, self.shake - dt * 2.5)
        mode = self.mode
        # Beweg de stippen (alleen bij draaien-modi)
        if mode in ("idle", "loading"):
            for i in range(self.n):
                if self.paused[i]:
                    self.pause_left[i] -= dt
                    if self.pause_left[i] <= 0:
                        self.paused[i] = False
                        self.angles[i] = 0.0
                else:
                    self.angles[i] += self.speed * dt
                    if self.angles[i] >= 2 * math.pi:
                        self.angles[i] -= 2 * math.pi
                        # Pauze na het rondje (de stagger-delay)
                        if mode == "loading":
                            self.paused[i] = True
                            self.pause_left[i] = self.pause_i[i]

    def _stip_pos(self, i):
        """Positie van stip i in de huidige modus."""
        mode = self.mode
        if mode in ("thinking", "error"):
            return (self.cx, self.cy)  # midden
        if mode == "tool" and 1 <= self.tool <= 6:
            corners = _hex_corners(self.cx, self.cy, self.r)
            return corners[self.tool - 1]
        # idle / loading: draaien rond de cirkel
        ang = self.angles[i]
        return (self.cx + self.r * math.cos(ang),
                self.cy + self.r * math.sin(ang))

    def draw(self):
        cv = self.canvas
        cv.delete("hex_all")
        cx, cy, r = self.cx, self.cy, self.r
        # Tril-offset
        sx = sy = 0.0
        if self.shake > 0:
            sx = (random.random() - 0.5) * 8 * self.shake
            sy = (random.random() - 0.5) * 8 * self.shake
        cx += sx
        cy += sy
        corners = _hex_corners(cx, cy, r)
        # Grijze lijnen tussen hoekpunten
        for i in range(6):
            x1, y1 = corners[i]
            x2, y2 = corners[(i + 1) % 6]
            cv.create_line(x1, y1, x2, y2, fill=self.line_color,
                           width=2, tags="hex_all")
        # Hoek-punten
        for (x, y) in corners:
            cv.create_oval(x - 3, y - 3, x + 3, y + 3,
                           fill=self.point_color, outline="", tags="hex_all")
        # Stippen
        dot_r = 7
        col = self.error_color if self.error else self.dot_color
        for i in range(self.n):
            x, y = self._stip_pos(i)
            cv.create_oval(x - dot_r, y - dot_r, x + dot_r, y + dot_r,
                           fill=col, outline="#111111", width=1, tags="hex_all")
