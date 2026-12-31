"""Uranium-orb: het morphend 3D-achtige bolletje (tkinter-canvas).

Port van de web-orb naar pure tkinter: een bol met 3D-projectie,
gouden-hoek-deeltjes, geel/groen-verloop en rings/ripple/glitch/energy.
Reusebaar: zowel het laadscherm-logo als het orb boven de chat.
"""
import math

YELLOW = (255, 210, 74)
GREEN = (111, 220, 140)

PARAM_NAMES = ["morph", "ring", "spin", "flow", "fire", "pulse", "heat",
               "ember", "ripple", "glitch", "bright", "core", "effort",
               "energy", "flush", "scatter"]

ORB_PARAMS = {
    "idle":    [0.00, 0.0, 0.35, 0.10, 0.10, 0.5, 0.00, 0.00, 0.0, 0, 0.85, 0.15, 0, 0.05, 0.00, 0.00],
    "wake":    [0.04, 0.0, 0.70, 0.20, 0.35, 1.0, 0.15, 0.00, 0.3, 0, 1.15, 0.45, 0, 0.60, 1.00, 0.00],
    "listen":  [0.08, 0.0, 0.45, 0.20, 0.20, 0.8, 0.05, 0.00, 1.0, 0, 1.00, 0.30, 0, 0.20, 0.00, 0.12],
    "easy":    [0.40, 0.0, 0.60, 0.35, 0.25, 1.0, 0.12, 0.00, 0.0, 0, 1.00, 0.35, 1, 0.30, 0.00, 0.00],
    "normal":  [0.70, 0.0, 1.00, 0.60, 0.50, 1.6, 0.35, 0.15, 0.0, 0, 1.10, 0.50, 2, 0.55, 0.00, 0.00],
    "hard":    [1.00, 0.0, 2.00, 1.10, 0.97, 2.8, 0.95, 1.00, 0.0, 0, 1.30, 1.00, 3, 0.80, 0.00, 0.00],
    "tool":    [0.35, 0.9, 1.20, 0.80, 0.45, 2.0, 0.35, 0.00, 0.0, 0, 1.10, 0.55, 0, 0.45, 0.00, 0.00],
    "speak":   [0.62, 0.0, 0.80, 0.50, 0.60, 1.6, 0.30, 0.10, 0.0, 0, 1.15, 0.60, 0, 0.60, 0.00, 0.00],
    "success": [0.04, 0.0, 0.60, 0.30, 0.30, 1.0, 0.20, 0.00, 0.0, 0, 1.30, 0.70, 0, 0.80, 0.60, 0.00],
    "error":   [0.20, 0.0, 0.20, 0.10, 0.05, 0.3, 0.00, 0.00, 0.0, 1, 0.70, 0.10, 0, 0.00, 0.00, 1.00],
}


class Orb:
    def __init__(self, canvas, size=110, cx=0, cy=0, n_particles=70):
        self.canvas = canvas
        self.size = size
        self.cx = cx
        self.cy = cy
        self.n = n_particles
        self.t = 0.0
        self.state = "idle"
        self.state_age = 0.0
        self.v = list(ORB_PARAMS["idle"])
        self.amp = 0.0
        self.wake_age = -1e9
        self.done_age = -1e9
        self.err_age = -1e9
        self.tools = 0
        self.effort = "normal"
        # Deeltjes op een bol (gouden hoek)
        self.parts = []
        phi = math.pi * (3 - math.sqrt(5))
        for i in range(self.n):
            y = 1 - (i / (self.n - 1)) * 2
            r = math.sqrt(max(0.0, 1 - y * y))
            th = phi * i
            self.parts.append([math.cos(th) * r, y, math.sin(th) * r,
                               ((i * 7) % 10) / 10.0])
        self._items = []  # canvas-item-ids voor cleanup

    def set_size(self, size, cx, cy):
        self.size = size
        self.cx = cx
        self.cy = cy

    def set_mood(self, mood):
        self.state = mood or "idle"
        self.state_age = 0.0
        if mood == "idle":
            self.wake_age = -1e9
            self.done_age = -1e9
        if mood == "thinking":
            self.effort = "normal"
            self.tools = 0
        if mood == "acting":
            self.tools = 1
        elif mood != "acting":
            self.tools = 0
        if mood in ("speaking", "acting"):
            self.amp = 0.5 if mood == "speaking" else 0.25
        else:
            self.amp = 0.0

    def _state_for(self):
        now = self.t
        if now - self.err_age < 2.6:
            return "error"
        if now - self.wake_age < 0.7:
            return "wake"
        if self.state == "thinking":
            return "tool" if self.tools > 0 else (
                "hard" if self.effort == "hard" else
                "easy" if self.effort == "easy" else "normal")
        if self.state == "speaking":
            return "speak"
        if now - self.done_age < 1.8:
            return "success"
        if self.state == "listening":
            return "listen"
        return "idle"

    def step(self, dt):
        tgt = ORB_PARAMS[self._state_for()]
        k = 1 - math.exp(-max(0.0, min(dt, 0.25)) / 0.32)
        for j in range(len(self.v)):
            self.v[j] += (tgt[j] - self.v[j]) * k
        self.state_age += dt
        self.t += dt

    def draw(self):
        cv = self.canvas
        cv.delete("orb_all")
        (morph, ring, spin, flow, fire, pulse, heat, ember, ripple, glitch,
         bright, core, effort, energy, flush, scatter) = self.v
        R = self.size / 2 - 6
        cx, cy = self.cx, self.cy
        yaw = self.t * spin * 0.5
        pitch = math.sin(self.t * 0.3) * 0.35 + 0.3

        def _ch(v):
            return max(0, min(255, int(v)))

        def _hex(r, g, b):
            return "#%02x%02x%02x" % (_ch(r), _ch(g), _ch(b))

        # --- 1. GLOEI-KERN (altijd visueel, pulsing) ---
        pulse_a = 0.5 + 0.5 * math.sin(self.t * 2.0)
        glow_r = R * (1.0 + 0.06 * pulse_a)
        # concentrische circles van donker → licht = glow-effect (tkinter heeft
        # geen alpha, dus omgaan met lagen)
        for i in range(6, 0, -1):
            f = i / 6.0
            rr = glow_r * f
            col = (YELLOW[0] * (1 - f) + 15 * f,
                   YELLOW[1] * (1 - f) + 10 * f,
                   YELLOW[2] * (1 - f) + 20 * f)
            cv.create_oval(cx - rr, cy - rr, cx + rr, cy + rr,
                           fill=_hex(*col), outline="", tags="orb_all")
        # Heldere kern
        core_r = R * 0.34 * (0.85 + 0.15 * pulse_a) * (0.6 + 0.4 * core)
        cv.create_oval(cx - core_r, cy - core_r, cx + core_r, cy + core_r,
                       fill=_hex(255, 235, 170), outline="", tags="orb_all")

        # --- 2. Deeltjes (met gloei-halo) ---
        pts = []
        for (x, y, z, rnd) in self.parts:
            w = morph * (0.85 + 0.3 * rnd)
            ax = math.cos(self.t * 2 + 0.6)
            az = math.sin(self.t * 2 + 0.6)
            d = x * ax + z * az
            kk = 1 - 0.5 * w
            x = x - d * ax * (1 - kk)
            z = z - d * az * (1 - kk)
            a = w * (2.6 * y + 1.1 * math.sin(self.t + 1.8 * x))
            ca, sa = math.cos(a), math.sin(a)
            nx = x * ca + z * sa
            z = -x * sa + z * ca
            x = nx
            x1 = x * math.cos(yaw) + z * math.sin(yaw)
            z1 = -x * math.sin(yaw) + z * math.cos(yaw)
            y2 = y * math.cos(pitch) - z1 * math.sin(pitch)
            z2 = y * math.sin(pitch) + z1 * math.cos(pitch)
            depth = (z2 + 1.2) / 2.4
            px = cx + x1 * R * (0.55 + 0.45 * depth)
            py = cy + y2 * R * (0.55 + 0.45 * depth) * 0.9
            pts.append((px, py, depth, rnd, (x, y, z)))

        for (px, py, depth, rnd, (x0, y0, z0)) in pts:
            lit = max(0.0, -0.55 * x0 - 0.5 * y0 + 0.67 * z0)
            litc = min(1.0, lit)
            gr = 1 - min(1.0, max(0.0, depth) * 1.3)
            col = (YELLOW[0] * litc + GREEN[0] * gr * 0.4,
                   YELLOW[1] * litc + GREEN[1] * gr * 0.4,
                   YELLOW[2] * litc + GREEN[2] * gr * 0.4)
            alpha = (0.05 + 0.75 * (litc ** 1.4) * (1 - 0.65 * morph)
                     + 0.35 * depth * depth) * (0.55 + 0.45 * bright)
            alpha = max(0.0, min(1.0, alpha))
            r = 2.2 + 3.2 * depth  # iets groter dan voorheen
            # Gloei-halo (grote donker cirkel) + heldere stip
            halo_r = r * 2.6
            halo_col = (col[0] * 0.3, col[1] * 0.3, col[2] * 0.3)
            cv.create_oval(px - halo_r, py - halo_r, px + halo_r, py + halo_r,
                           fill=_hex(*halo_col), outline="", tags="orb_all")
            cv.create_oval(px - r, py - r, px + r, py + r,
                           fill=_hex(*col), outline="", tags="orb_all")

        # --- 3. Rings / ripple / glitch ---
        if ring > 0.01:
            cv.create_oval(cx - R * 1.05, cy - R * 0.3, cx + R * 1.05,
                           cy + R * 0.3, outline=_hex(*GREEN), width=1,
                           tags="orb_all")
        if ripple > 0.01 and self.state_age < 1.5:
            fr = self.state_age / 1.5
            cv.create_oval(cx - R * (0.4 + fr * 0.8), cy - R * (0.4 + fr * 0.8),
                           cx + R * (0.4 + fr * 0.8), cy + R * (0.4 + fr * 0.8),
                           outline=_hex(*YELLOW), width=2, tags="orb_all")
        if glitch > 0.01:
            for _ in range(4):
                yy = cy + (hash(_) % 100 - 50) * R / 50
                cv.create_line(cx - R, yy, cx + R, yy + 4,
                               fill=_hex(255, 90, 112), tags="orb_all")
