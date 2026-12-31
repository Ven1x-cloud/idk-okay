"""Uranium — tkinter desktop-GUI (géén website).

Volledig herbouwd in pure Python/tkinter: laadscherm (orb + hexagon +
stippen + laadbalk) en de 3-kolom-app (tabs | main | sidebar) met chat,
toestemmingen, switches, panic en systeem-paneel. De AI-agent draait in een
achtergrond-asyncio-thread; events worden via de Bridge naar de GUI gebracht.
"""
import asyncio
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

from . import loading as loading_mod
from . import ollama_auto
from . import overlay
from . import permissions
from .agent import agent
from .bridge import Bridge
from .config import MOCK, settings, update_settings
from .hexdots import HexDots
from .orb import Orb
from .widgets import RoundedButton

ACCENT = "#ffd24a"
ACCENT2 = "#2f8f4e"
OK = "#6fdc8c"
WARN = "#ffb454"
BAD = "#ff5c7a"
BG = "#050607"
PANEL = "#0b0d0a"
PANEL2 = "#12150e"
TXT = "#eef3e4"
DIM = "#9aa78c"
LINE = "#2a3220"

# Stijling voor access-switches: (bg, fg) per status
SW_STYLE = {"uit":   ("#2a2e28", "#7a8278"),
            "vraag": ("#4a3a1a", "#ffb454"),
            "aan":   ("#1d3a22", "#6fdc8c")}
SW_ORDER = ["uit", "vraag", "aan"]


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("⚛️ Uranium")
        self.root.configure(bg=BG)
        self.bridge = Bridge()
        self.busy = False
        self.panes = {}
        self.grants = {}
        self.grant_timers = {}
        self.panic_on = False
        self.overlay_active = False
        self._build_main()
        self._hide_main()
        self._show_splash()
        # Start de asyncio-agent-thread
        self._async_thread = threading.Thread(target=self._run_async,
                                              daemon=True, name="uranium-async")
        self._async_thread.start()
        # Start de overlay-cursor (Windows)
        overlay.start()
        self.overlay_active = overlay.is_running()
        # Animatie + polling
        self._anim_loop()
        self._poll()

    # ------------------------------------------------------------------
    # asyncio-thread
    # ------------------------------------------------------------------
    def _run_async(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self.bridge.set_loop(loop)
        permissions.set_loop(loop)
        permissions.set_emit(self.bridge.emit)
        self._loop = loop
        # Zelf-assemblage: Ollama + model (eerste start)
        if not MOCK and not ollama_auto.check_running():
            loop.call_soon_threadsafe(
                lambda: asyncio.ensure_future(self._self_assemble()))
        else:
            loading_mod.set_ready("Klaar")
            self.root.after(0, self._close_splash)
        loop.run_forever()

    async def _self_assemble(self):
        def _msg(text):
            loading_mod.set_loading(text)
            self.bridge.emit({"type": "install", "msg": text})
        await asyncio.to_thread(ollama_auto.ensure, settings["model"], _msg)
        loading_mod.set_ready("Klaar")
        # Splash dicht, main tonen
        self.root.after(0, self._close_splash)

    # ------------------------------------------------------------------
    # splash / laadscherm
    # ------------------------------------------------------------------
    def _show_splash(self):
        self.splash = tk.Toplevel(self.root)
        self.splash.overrideredirect(True)
        self.splash.attributes("-topmost", True)
        w = self.root.winfo_screenwidth()
        h = self.root.winfo_screenheight()
        sw, sh = w // 2, h // 2
        self.splash.geometry(f"{sw}x{sh}+{(w-sw)//2}+{(h-sh)//2}")
        self.splash.configure(bg=BG)
        cv = tk.Canvas(self.splash, width=sw, height=sh, bg=BG,
                      highlightthickness=0)
        cv.pack()
        self.splash_canvas = cv
        # orb + hexdots + laadbalk + status
        self.splash_orb = Orb(cv, size=120, cx=sw // 2, cy=sh // 2 - 60)
        self.splash_hex = HexDots(cv, cx=sw // 2, cy=sh // 2 + 60, r=52)
        self.splash_bar = cv.create_rectangle(sw // 2 - 120, sh - 70,
                                              sw // 2 + 120, sh - 58,
                                              fill=PANEL2, outline=LINE, width=1)
        self.splash_barfill = cv.create_rectangle(sw // 2 - 120, sh - 70,
                                                  sw // 2 - 120, sh - 58,
                                                  fill=ACCENT, outline="")
        self.splash_status = tk.Label(self.splash, text="Opstarten…",
                                      bg=BG, fg=DIM,
                                      font=("Segoe UI", 11))
        self.splash_status.place(x=sw // 2 - 120, y=sh - 40, width=240)
        self.splash.bind("<Destroy>", lambda e: setattr(self, "splash", None))

    def _close_splash(self):
        try:
            if getattr(self, "splash", None):
                self.splash.destroy()
        except Exception:
            pass
        self._show_main()

    def _update_splash(self):
        if not getattr(self, "splash", None):
            return
        st = loading_mod.get()
        self.splash_orb.set_mood("error" if st["error"] else
                                ("thinking" if st["mode"] == "thinking" else
                                 ("tool" if st["mode"] == "tool" else "idle")))
        self.splash_hex.set_state(st["mode"], st["tool"], st["error"])
        self.splash_orb.step(1 / 30)
        self.splash_hex.step(1 / 30)
        sw = self.splash.winfo_width()
        self.splash_orb.set_size(120, sw // 2, sw // 2 - 60)
        self.splash_hex.set_geometry(sw // 2, sw // 2 + 60, 52)
        self.splash_orb.draw()
        self.splash_hex.draw()
        # laadbalk
        if st["error"]:
            self.splash_canvas.delete(self.splash_barfill)
            self.splash_barfill = self.splash_canvas.create_rectangle(
                sw // 2 - 120, self.splash.winfo_height() - 70,
                sw // 2 + 120, self.splash.winfo_height() - 58,
                fill=BAD, outline="")
        elif st["mode"] == "ready":
            self.splash_canvas.delete(self.splash_barfill)
            self.splash_barfill = self.splash_canvas.create_rectangle(
                sw // 2 - 120, self.splash.winfo_height() - 70,
                sw // 2 + 120, self.splash.winfo_height() - 58,
                fill=OK, outline="")
        elif st["progress"]:
            w = 240 * st["progress"] / 100
            self.splash_canvas.delete(self.splash_barfill)
            self.splash_barfill = self.splash_canvas.create_rectangle(
                sw // 2 - 120, self.splash.winfo_height() - 70,
                sw // 2 - 120 + w, self.splash.winfo_height() - 58,
                fill=ACCENT, outline="")
        self.splash_status.config(
            text=st["error_msg"] if st["error"] else st["message"],
            fg=BAD if st["error"] else DIM)

    # ------------------------------------------------------------------
    # main layout
    # ------------------------------------------------------------------
    def _build_main(self):
        self.main_frame = tk.Frame(self.root, bg=BG)
        # header
        self.header = tk.Frame(self.main_frame, bg=PANEL)
        self.header.pack(side=tk.TOP, fill=tk.X)
        tk.Label(self.header, text="⚛️ Uranium", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 13, "bold")).pack(side=tk.LEFT, padx=14, pady=8)
        self.status_dot = tk.Canvas(self.header, width=10, height=10,
                                   bg=PANEL, highlightthickness=0)
        self.status_dot.pack(side=tk.LEFT, padx=(0, 6))
        self.status_dot.create_oval(1, 1, 9, 9, fill=DIM)
        self.status_txt = tk.Label(self.header, text="verbinden…",
                                   bg=PANEL, fg=DIM, font=("Segoe UI", 11))
        self.status_txt.pack(side=tk.LEFT, padx=4)
        self.prov_badge = tk.Label(self.header, text="lokaal", bg=PANEL2,
                                   fg=TXT, font=("Segoe UI", 10))
        self.prov_badge.pack(side=tk.LEFT, padx=6)
        tk.Label(self.header, text="", bg=PANEL).pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.panic_btn = RoundedButton(self.header, "Paniek", "#3a1a22",
                                       "#ff8fa3", "#551d2d", radius=8,
                                       padx=14, pady=5, font=("Segoe UI", 11),
                                       command=self._toggle_panic)
        self.panic_btn.pack(side=tk.RIGHT, padx=10, pady=6)

        # body: left | center | right
        body = tk.Frame(self.main_frame, bg=BG)
        body.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self._build_left(body)
        self._build_center(body)
        self._build_right(body)
        self.body = body

    def _build_left(self, body):
        left = tk.Frame(body, bg=PANEL, width=210)
        left.pack(side=tk.LEFT, fill=tk.Y)
        left.pack_propagate(False)
        tk.Label(left, text="⚛️ Uranium", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 11, "bold")).pack(padx=14, pady=(14, 8))
        self.tabs_frame = tk.Frame(left, bg=PANEL)
        self.tabs_frame.pack(fill=tk.X, padx=8)
        self.tab_buttons = {}
        for name, ico in [("Home", "🏠"), ("Settings", "⚙️"), ("Logs", "📋")]:
            b = RoundedButton(self.tabs_frame, f"{ico} {name}", PANEL,
                              DIM, PANEL2, radius=8, padx=10, pady=6,
                              font=("Segoe UI", 11),
                              command=lambda n=name: self._set_tab(n))
            b.pack(fill=tk.X, pady=2)
            self.tab_buttons[name] = b
        self._set_tab("Home")
        tk.Label(left, text="Tier-3 AI-agent · lokaal + cloud",
                 bg=PANEL, fg=DIM, font=("Segoe UI", 9)).pack(side=tk.BOTTOM,
                                                             padx=14, pady=10)

    def _build_center(self, body):
        center = tk.Frame(body, bg=BG)
        center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.panes = {}
        self.pane_home = self._build_home_pane(center)
        self.pane_settings = self._build_settings_pane(center)
        self.pane_logs = self._build_logs_pane(center)
        self.panes = {"Home": self.pane_home, "Settings": self.pane_settings,
                      "Logs": self.pane_logs}

    def _build_home_pane(self, parent):
        pane = tk.Frame(parent, bg=BG)
        # orb + hexagon + status
        top = tk.Frame(pane, bg=BG)
        top.pack(side=tk.TOP, fill=tk.X, padx=16, pady=(12, 4))
        orb_wrap = tk.Frame(top, bg=BG, width=180, height=180)
        orb_wrap.pack(side=tk.LEFT)
        orb_wrap.pack_propagate(False)
        self.orb_canvas = tk.Canvas(orb_wrap, width=180, height=180,
                                    bg=BG, highlightthickness=0)
        self.orb_canvas.pack()
        # Logo: orb (bolletje) + hexagon (hoekpunten + grijze lijnen) eromheen
        self.orb = Orb(self.orb_canvas, size=120, cx=90, cy=90)
        self.hex = HexDots(self.orb_canvas, cx=90, cy=90, r=80, n_dots=6)
        self.orb_lbl = tk.Label(orb_wrap, text="uranium · idle", bg=BG,
                                fg=DIM, font=("Segoe UI", 9))
        self.orb_lbl.pack(side=tk.BOTTOM, fill=tk.X)
        status_card = tk.Frame(top, bg=PANEL, highlightbackground=LINE,
                               highlightthickness=1)
        status_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(16, 0))
        tk.Label(status_card, text="WAT DE AI NU DOET", bg=PANEL, fg=DIM,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=12, pady=(8, 2))
        self.status_now = tk.Label(status_card, text="wacht op een opdracht",
                                   bg=PANEL, fg=ACCENT,
                                   font=("Segoe UI", 13, "bold"))
        self.status_now.pack(anchor="w", padx=12, pady=(0, 10))
        # chat head
        chat_head = tk.Frame(pane, bg=BG)
        chat_head.pack(side=tk.TOP, fill=tk.X, padx=16, pady=(8, 2))
        tk.Label(chat_head, text="CHAT", bg=BG, fg=DIM,
                 font=("Segoe UI", 10)).pack(side=tk.LEFT)
        RoundedButton(chat_head, "Wis geschiedenis", PANEL2, TXT, PANEL,
                      radius=8, padx=10, pady=4, font=("Segoe UI", 10),
                      command=self._clear_history).pack(side=tk.RIGHT, padx=4)
        # chat
        self.chat = tk.Text(pane, bg=BG, fg=TXT, height=12, wrap=tk.WORD,
                            font=("Segoe UI", 12), relief=tk.FLAT,
                            padx=12, pady=8)
        self.chat.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=16, pady=4)
        self.chat.configure(state=tk.DISABLED)
        for tag, col in [("user", ACCENT), ("ai", PANEL2), ("sys", DIM),
                         ("err", BAD), ("action", DIM), ("hint", "#5a6355")]:
            self.chat.tag_configure(tag, foreground=col,
                                    font=("Segoe UI", 12) if tag not in ("sys", "action", "hint") else ("Segoe UI", 10))
        # input bar
        inbar = tk.Frame(pane, bg=PANEL)
        inbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.msg_entry = tk.Entry(inbar, bg=PANEL2, fg=TXT,
                                  insertbackground=TXT, relief=tk.FLAT,
                                  font=("Segoe UI", 12))
        self.msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(12, 6), pady=10)
        self.msg_entry.bind("<Return>", lambda e: self._send())
        self.send_btn = RoundedButton(inbar, "Verstuur", ACCENT, "#111",
                                      "#e6c042", radius=10, padx=16, pady=6,
                                      font=("Segoe UI", 11, "bold"),
                                      command=self._send)
        self.send_btn.pack(side=tk.RIGHT, padx=10, pady=8)
        return pane

    def _build_settings_pane(self, parent):
        pane = tk.Frame(parent, bg=BG)
        sb = tk.Scrollbar(pane, orient=tk.VERTICAL)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        text = tk.Text(pane, bg=BG, fg=TXT, wrap=tk.WORD, relief=tk.FLAT,
                       padx=14, pady=10, font=("Segoe UI", 11), yscrollcommand=sb.set)
        sb.config(command=text.yview)
        text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        text.insert(tk.END, "AI-CURSOR\n")
        text.insert(tk.END, "Naam: ")
        self.cname = tk.Entry(text, width=20)
        self.cname.insert(0, settings.get("cursor_name", "AI"))
        self.cname.pack(side=tk.LEFT)
        self.cname.bind("<FocusOut>", lambda e: self._save_setting("cursor_name", self.cname.get()))
        text.insert(tk.END, "\nKleur: ")
        self.ccolor = tk.Entry(text, width=10)
        self.ccolor.insert(0, settings.get("cursor_color", ACCENT))
        self.ccolor.pack(side=tk.LEFT)
        self.ccolor.bind("<FocusOut>", lambda e: self._save_setting("cursor_color", self.ccolor.get()))

        text.insert(tk.END, "\n\nMOTOR\nModus: ")
        self.provider = ttk.Combobox(text, values=["lokaal", "claude"], width=12)
        self.provider.set(settings.get("provider", "lokaal"))
        self.provider.pack(side=tk.LEFT)
        self.provider.bind("<<ComboboxSelected>>", lambda e: self._set_provider(self.provider.get()))
        text.insert(tk.END, "\nModel: ")
        self.model_entry = tk.Entry(text, width=16)
        self.model_entry.insert(0, settings.get("model", "qwen3.5:4b"))
        self.model_entry.pack(side=tk.LEFT)
        RoundedButton(text, "Model opslaan", PANEL2, TXT, PANEL,
                      radius=8, padx=10, pady=3, font=("Segoe UI", 9),
                      command=lambda: self._save_setting("model", self.model_entry.get())).pack(side=tk.LEFT, padx=4)
        RoundedButton(text, "Test Ollama", PANEL2, TXT, PANEL,
                      radius=8, padx=10, pady=3, font=("Segoe UI", 9),
                      command=self._test_ollama).pack(side=tk.LEFT, padx=4)
        self.ollama_test = tk.Label(text, text="", fg=DIM)
        self.ollama_test.pack(side=tk.LEFT, padx=4)

        text.insert(tk.END, "\n\nSYSTEEM (RAM)\n")
        self.ram_bar = tk.Canvas(text, width=300, height=14, bg=BG, highlightthickness=0)
        self.ram_bar.pack(side=tk.LEFT, pady=4)
        self.ram_bar.create_rectangle(0, 0, 300, 14, fill=PANEL2, outline=LINE)
        self.ram_fill = self.ram_bar.create_rectangle(0, 0, 1, 14, fill=OK, outline="")
        self.ram_txt = tk.Label(text, text="laden…", fg=DIM)
        self.ram_txt.pack(side=tk.LEFT, pady=4)
        RoundedButton(text, "Ververs", PANEL2, TXT, PANEL,
                      radius=8, padx=10, pady=3, font=("Segoe UI", 9),
                      command=self._refresh_system).pack(side=tk.LEFT, pady=4)
        self.procs_box = tk.Frame(text)
        self.procs_box.pack(side=tk.LEFT, pady=4)
        return pane

    def _build_logs_pane(self, parent):
        pane = tk.Frame(parent, bg=BG)
        tk.Label(pane, text="AUDIT-LOG", bg=BG, fg=DIM,
                 font=("Segoe UI", 10)).pack(anchor="w", padx=16, pady=(12, 4))
        self.log_text = tk.Text(pane, bg=BG, fg=DIM, wrap=tk.WORD, relief=tk.FLAT,
                                font=("Consolas", 10), padx=14, pady=8)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 12))
        self.log_text.configure(state=tk.DISABLED)
        return pane

    def _build_right(self, body):
        right = tk.Frame(body, bg=PANEL, width=300)
        right.pack(side=tk.RIGHT, fill=tk.Y)
        right.pack_propagate(False)
        # Overclock
        self.overclock_btn = RoundedButton(right, "⚡ Overclock", "#2f333b",
                                           "#6b717c", "#3a4048", radius=10,
                                           padx=14, pady=10,
                                           font=("Segoe UI", 12, "bold"),
                                           command=self._toggle_overclock)
        self.overclock_btn.pack(fill=tk.X, padx=14, pady=(14, 12))
        # Switches
        tk.Label(right, text="ACCESS", bg=PANEL, fg=DIM,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=14)
        self.switches_box = tk.Frame(right, bg=PANEL)
        self.switches_box.pack(fill=tk.X, padx=14)
        CAPS = [("muis", "Access to mouse"), ("toetsenbord", "Access to keyboard"),
                ("bestanden", "Access to files"), ("shell", "Access to shell"),
                ("internet", "Access to internet"), ("apps", "Access to apps")]
        self.switch_vars = {}
        self.switch_btns = {}

        for cap, label in CAPS:
            row = tk.Frame(self.switches_box, bg=PANEL)
            row.pack(fill=tk.X, pady=3)
            tk.Label(row, text=label, bg=PANEL, fg=TXT, width=22,
                     anchor="w").pack(side=tk.LEFT)
            var = tk.StringVar(value=settings["switches"].get(cap, "uit"))
            self.switch_vars[cap] = var

            def _style(btn, state):
                bg, fg = SW_STYLE[state]
                btn.configure(text=state, bg=bg, fg=fg)

            def _toggle(c=cap, v=var, btn=None):
                cur = v.get()
                nxt = SW_ORDER[(SW_ORDER.index(cur) + 1) % len(SW_ORDER)]
                v.set(nxt)
                self._save_setting("switches", {c: nxt})
                if btn is not None:
                    _style(btn, nxt)

            btn = RoundedButton(row, var.get(), SW_STYLE[var.get()][0],
                                SW_STYLE[var.get()][1],
                                SW_STYLE[var.get()][0], radius=12,
                                padx=12, pady=4, font=("Segoe UI", 10, "bold"))
            btn.pack(side=tk.RIGHT)
            self.switch_btns[cap] = btn
            btn.configure(command=lambda b=btn: _toggle(btn=b))
            _style(btn, var.get())
        # Grants
        tk.Label(right, text="ACTIEVE TOESTEMMINGEN", bg=PANEL, fg=DIM,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(14, 4))
        self.grants_box = tk.Frame(right, bg=PANEL)
        self.grants_box.pack(fill=tk.X, padx=14)
        return right

    def _set_tab(self, name):
        for n, b in self.tab_buttons.items():
            b.configure(bg=PANEL2 if n == name else PANEL,
                        fg=TXT if n == name else DIM)
        for n, p in self.panes.items():
            p.pack_forget()
        pane = self.panes.get(name)
        if pane is not None:
            pane.pack(fill=tk.BOTH, expand=True)

    def _hide_main(self):
        self.main_frame.pack_forget()

    def _show_main(self):
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        self._set_mood("idle")
        self._render_switches()
        self._refresh_system()
        self._load_history()

    # ------------------------------------------------------------------
    # animatie + polling
    # ------------------------------------------------------------------
    def _anim_loop(self):
        dt = 1 / 30
        if getattr(self, "orb", None):
            self.orb.step(dt)
            self.orb.draw()
        if getattr(self, "hex", None):
            self.hex.step(dt)
            self.hex.draw()
        self._update_splash()
        self.root.after(33, self._anim_loop)

    def _poll(self):
        try:
            while True:
                ev = self.bridge.queue.get_nowait()
                self._handle_event(ev)
        except Exception:
            pass
        # grants tick
        self._tick_grants()
        self.root.after(80, self._poll)

    def _handle_event(self, ev):
        t = ev.get("type")
        if t == "chat":
            self._add_msg("user" if ev.get("role") == "user" else "ai", ev.get("text", ""))
            self._set_mood("speaking" if ev.get("role") == "ai" else "idle")
        elif t == "error":
            self._add_msg("err", ev.get("text", ""))
            loading_mod.set_error(ev.get("text", "fout"))
        elif t == "install":
            loading_mod.set_loading(ev.get("msg", ""))
        elif t == "running":
            self.busy = ev.get("on", False)
            self.send_btn.configure(state=tk.NORMAL if not self.busy else tk.DISABLED)
            if ev.get("on"):
                self._set_mood("thinking")
            else:
                self._set_mood("idle")
                self._refresh_system()
        elif t == "action":
            self._add_msg("action", ev.get("text", ""))
            self._set_mood("acting")
        elif t == "cursor":
            self._set_mood("acting")
        elif t == "panic":
            self.panic_on = ev.get("on", False)
            self._render_panic()
            self._set_mood("error" if self.panic_on else "idle")
        elif t == "approval":
            self._show_approval(ev)
        elif t == "approval_resolved":
            self._resolve_approval_card(ev)
        elif t == "grant":
            self.grants[ev["capability"]] = ev.get("expires")
            self._render_grants()
        elif t == "audit":
            self._add_log(ev["entry"])
        elif t == "history_cleared":
            self._set_chat_hint()

    # ------------------------------------------------------------------
    # mood / status
    # ------------------------------------------------------------------
    def _set_mood(self, mood):
        if getattr(self, "orb", None):
            self.orb.set_mood(mood)
        # Hexagon mee laten reageren op de AI-status
        if getattr(self, "hex", None):
            hmode = {"idle": "idle", "thinking": "thinking",
                     "acting": "tool", "speaking": "idle",
                     "error": "error"}.get(mood, "idle")
            htool = 1 if mood == "acting" else 0
            self.hex.set_state(hmode, htool, mood == "error")
        if getattr(self, "orb_lbl", None):
            self.orb_lbl.config(text="uranium · " + (mood or "idle"))
        txt = {"idle": "wacht op een opdracht", "thinking": "denkt…",
               "acting": "beweegt de muis", "speaking": "praat terug",
               "error": "fout — stop"}.get(mood, "wacht op een opdracht")
        col = {"thinking": WARN, "acting": ACCENT, "speaking": OK,
               "error": BAD}.get(mood, ACCENT)
        if getattr(self, "status_now", None):
            self.status_now.config(text=txt, fg=col)
        # Header-status mee-updaten (dot + tekst)
        self._set_header_status(mood)

    def _set_header_status(self, mood):
        """Header-statustekst + kleur-dot afhankelijk van mood/connection."""
        if not getattr(self, "status_txt", None):
            return
        if mood == "error":
            txt, col = "fout", BAD
        elif mood == "thinking":
            txt, col = "denkt…", WARN
        elif mood in ("acting", "speaking"):
            txt, col = "actief", OK
        else:
            txt, col = "verbonden", OK
        self.status_txt.config(text=txt, fg=col)
        if getattr(self, "status_dot", None):
            self.status_dot.delete("dot")
            self.status_dot.create_oval(1, 1, 9, 9, fill=col, tags="dot")

    # ------------------------------------------------------------------
    # chat
    # ------------------------------------------------------------------
    def _add_msg(self, cls, text):
        if not getattr(self, "chat", None):
            return
        self.chat.configure(state=tk.NORMAL)
        # Verwijder de leeg-hint als er bericht komt
        if self.chat.tag_ranges("hint"):
            self.chat.delete("hint.first", "hint.last")
        self.chat.insert(tk.END, (text or "") + "\n\n", cls)
        self.chat.see(tk.END)
        self.chat.configure(state=tk.DISABLED)

    def _set_chat_hint(self):
        """Toon een dim hint als de chat leeg is."""
        if not getattr(self, "chat", None):
            return
        self.chat.configure(state=tk.NORMAL)
        self.chat.delete("1.0", tk.END)
        self.chat.insert(tk.END,
                         "Geef een opdracht aan de AI — bijvoorbeeld "
                         "'open nota's' of 'teken een vierkantje'.\n",
                         "hint")
        self.chat.configure(state=tk.DISABLED)

    def _add_log(self, entry):
        if not getattr(self, "log_text", None):
            return
        t = time.strftime("%H:%M:%S", time.localtime(entry.get("ts", time.time())))
        line = f"{t}  {entry.get('action','')}  {entry.get('detail','')}\n"
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, line)
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)

    # ------------------------------------------------------------------
    # approvals
    # ------------------------------------------------------------------
    def _show_approval(self, ev):
        self._pending_card = ev
        dlg = tk.Toplevel(self.root)
        dlg.title("Toestemming gevraagd")
        dlg.attributes("-topmost", True)
        tk.Label(dlg, text=f"Toestemming gevraagd\n\n{ev['capability']}\n{ev.get('reason','')}",
                 bg=BG, fg=TXT, justify=tk.LEFT, padx=16, pady=12).pack()
        row = tk.Frame(dlg, bg=BG)
        row.pack(pady=6)
        for label, secs in [("1 min", 60), ("5 min", 300), ("15 min", 900)]:
            RoundedButton(row, label, ACCENT, "#111", "#e6c042", radius=10,
                          padx=10, pady=4, font=("Segoe UI", 10, "bold"),
                          command=lambda s=secs: self._answer_approval(ev["id"], True, s)).pack(side=tk.LEFT, padx=4)
        RoundedButton(row, "Weiger", "#3a1a22", "#ff8fa3", "#551d2d", radius=10,
                      padx=10, pady=4, font=("Segoe UI", 10, "bold"),
                      command=lambda: self._answer_approval(ev["id"], False, 60)).pack(side=tk.LEFT, padx=4)
        dlg.bind("<Destroy>", lambda e: setattr(self, "_pending_card", None))

    def _answer_approval(self, pid, ok, seconds):
        self.bridge.resolve(pid, ok, seconds)
        self._resolve_approval_card({"id": pid, "ok": ok})

    def _resolve_approval_card(self, ev):
        pass  # Dialog wordt auto-gesloten via destroy; hier geen inline-card

    # ------------------------------------------------------------------
    # switches / grants / panic / settings
    # ------------------------------------------------------------------
    def _render_switches(self):
        if not getattr(self, "switch_vars", None):
            return
        for cap, var in self.switch_vars.items():
            state = settings["switches"].get(cap, "uit")
            var.set(state)
            btn = getattr(self, "switch_btns", {}).get(cap)
            if btn is not None:
                bg, fg = SW_STYLE[state]
                btn.configure(text=state, bg=bg, fg=fg)

    def _render_grants(self):
        if not getattr(self, "grants_box", None):
            return
        for w in self.grants_box.winfo_children():
            w.destroy()
        now = time.time()
        for cap, exp in list(self.grants.items()):
            if exp and exp < now:
                del self.grants[cap]
                continue
            row = tk.Frame(self.grants_box, bg=PANEL)
            row.pack(fill=tk.X, pady=3)
            tk.Label(row, text=f"✓ {cap}", bg=PANEL, fg=OK, width=14, anchor="w").pack(side=tk.LEFT)
            lbl = tk.Label(row, text="…", bg=PANEL, fg=DIM)
            lbl.pack(side=tk.LEFT)
            lbl._cap = cap
            RoundedButton(row, "×", PANEL, BAD, PANEL2, radius=8,
                          padx=10, pady=3, font=("Segoe UI", 12),
                          command=lambda c=cap: self._revoke(c)).pack(side=tk.RIGHT)
        if not self.grants:
            tk.Label(self.grants_box, text="Geen actieve toestemmingen.",
                     bg=PANEL, fg=DIM).pack(pady=4)

    def _tick_grants(self):
        if not getattr(self, "grants_box", None):
            return
        now = time.time()
        for child in self.grants_box.winfo_children():
            lbl = getattr(child, "_label", None)
        # update timers
        for cap, exp in list(self.grants.items()):
            if exp and exp < now:
                del self.grants[cap]
                self._render_grants()

    def _revoke(self, cap):
        permissions.perm.revoke(cap)
        self.grants.pop(cap, None)
        self._render_grants()

    def _render_panic(self):
        if not getattr(self, "panic_btn", None):
            return
        if self.panic_on:
            self.panic_btn.configure(text="Hervat AI", bg=ACCENT, fg="#111")
            self.root.configure(bg=BAD)
        else:
            self.panic_btn.configure(text="Paniek", bg="#3a1a22", fg="#ff8fa3")
            self.root.configure(bg=BG)

    def _toggle_panic(self):
        on = not self.panic_on
        self.panic_on = on
        permissions.perm.set_panic(on)
        self.bridge.emit({"type": "panic", "on": on})
        self._render_panic()

    def _save_setting(self, key, value):
        if key == "switches":
            sw = dict(settings["switches"])
            sw.update(value or {})
            update_settings({"switches": sw})
        else:
            update_settings({key: value})

    def _set_provider(self, p):
        update_settings({"provider": p})
        self.prov_badge.config(text=p, fg=TXT)
        self._refresh_overclock()

    def _toggle_overclock(self):
        if settings.get("provider") == "claude":
            self._set_provider("lokaal")
            self._add_msg("sys", "Overclock uit — terug naar lokaal (Ollama).")
        else:
            self._set_provider("claude")
            self._add_msg("sys", "⚡ Overclock ingeschakeld — Claude (cloud) actief.")

    def _refresh_overclock(self):
        if not getattr(self, "overclock_btn", None):
            return
        on = settings.get("provider") == "claude"
        if on:
            self.overclock_btn.configure(text="⚡ Overclock · actief", bg=ACCENT2, fg="#fff")
        else:
            self.overclock_btn.configure(text="⚡ Overclock", bg="#2f333b", fg="#6b717c")

    # ------------------------------------------------------------------
    # systeem / RAM
    # ------------------------------------------------------------------
    def _refresh_system(self):
        if not getattr(self, "ram_bar", None):
            return
        try:
            import psutil
            vm = psutil.virtual_memory()
            self.ram_bar.delete(self.ram_fill)
            w = 300 * vm.percent / 100
            col = OK if vm.percent < 80 else WARN if vm.percent < 92 else BAD
            self.ram_fill = self.ram_bar.create_rectangle(0, 0, w, 14, fill=col, outline="")
            used = (vm.total - vm.available) / 1073741824
            tot = vm.total / 1073741824
            self.ram_txt.config(text=f"{used:.1f} / {tot:.1f} GB ({vm.percent}%)")
            # procs
            for w2 in self.procs_box.winfo_children():
                w2.destroy()
            for p in sorted(psutil.process_iter(["pid", "name", "memory_info"]),
                            key=lambda x: -(x.info["memory_info"].rss if x.info["memory_info"] else 0))[:6]:
                try:
                    rss = (p.info["memory_info"].rss or 0) / 1048576
                    row = tk.Frame(self.procs_box)
                    row.pack(fill=tk.X)
                    tk.Label(row, text=str(p.info["name"] or "?"), width=18, anchor="w").pack(side=tk.LEFT)
                    tk.Label(row, text=f"{rss:.0f} MB", fg=DIM).pack(side=tk.LEFT)
                    RoundedButton(row, "×", PANEL, BAD, PANEL2, radius=8,
                                  padx=10, pady=3, font=("Segoe UI", 12),
                                  command=lambda pid=p.info["pid"]: self._kill_proc(pid)).pack(side=tk.LEFT)
                except Exception:
                    pass
        except Exception:
            self.ram_txt.config(text="niet bereikbaar")

    def _kill_proc(self, pid):
        try:
            import psutil
            name = psutil.Process(pid).name()
            psutil.Process(pid).kill()
            self._add_log({"ts": time.time(), "action": "process_kill",
                           "detail": f"{name} ({pid})"})
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Ollama test + history
    # ------------------------------------------------------------------
    def _test_ollama(self):
        import requests
        try:
            s = requests.Session()
            s.trust_env = False
            r = s.get(settings["ollama_url"].rstrip("/") + "/api/tags", timeout=4)
            models = [m.get("name", "?") for m in r.json().get("models", [])]
            self.ollama_test.config(text=f"✓ {len(models)} modellen", fg=OK)
        except Exception:
            self.ollama_test.config(text="✕ niet bereikbaar", fg=BAD)

    def _clear_history(self):
        from . import history as history_mod
        history_mod.clear()
        self._set_chat_hint()

    def _load_history(self):
        from . import history as history_mod
        msgs = history_mod.load()
        if not msgs:
            self._set_chat_hint()
        for m in msgs:
            self._add_msg("user" if m.get("role") == "user" else "ai", m.get("content", ""))

    # ------------------------------------------------------------------
    # send
    # ------------------------------------------------------------------
    def _send(self):
        text = self.msg_entry.get().strip()
        if not text or self.busy:
            return
        self.msg_entry.delete(0, tk.END)
        self._add_msg("user", text)
        from . import history as history_mod
        history_mod.append("user", text)
        loop = getattr(self, "_loop", None)
        if loop:
            loop.call_soon_threadsafe(
                lambda t=text: asyncio.ensure_future(agent.handle(t)))
        else:
            # Fallback: direct draaien
            threading.Thread(target=lambda: asyncio.run(agent.handle(text)),
                             daemon=True).start()


def run():
    root = tk.Tk()
    # Sla de focus-issue met de overlay op: rook venster groot
    try:
        root.geometry("1280x820")
    except Exception:
        pass
    App(root)
    root.mainloop()
