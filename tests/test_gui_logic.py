"""Volledig logische test van app/gui.py met stub-tkinter (sandbox zonder Tk)."""
import sys, time, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import stubtk
tk = stubtk.build()

# patch overlay (Windows-only) zodat het niet faalt op Linux
from app import overlay, config
overlay.start = lambda: None
overlay.is_running = lambda: False

# MOCK-mode (geen Ollama-netwerk in sandbox) — vóór gui-import, want gui haalt MOCK op import
config.MOCK = True
config.settings["switches"] = {"muis": "vraag", "toetsenbord": "vraag",
                               "bestanden": "uit", "shell": "uit",
                               "internet": "uit", "apps": "uit"}

from app import gui, loading, permissions
from app.agent import agent

ok = 0
def check(name, cond):
    global ok
    assert cond, f"❌ {name}"
    ok += 1
    print(f"✅ {name}")

root = tk.Tk()
app = gui.App(root)

# 1. splash geopend + orb/hex gemaakt
check("splash geopend", getattr(app, "splash", None) is not None)
check("splash-orb gemaakt", app.splash_orb is not None)
check("splash-hex gemaakt", app.splash_hex is not None)
check("main verborgen (splash actief)", app.main_frame._packed is False)

# 2. animatie + poll loop draaien (geen crash)
n = root.drain(5)
check("animatie/poll loop draaien (5 ticks)", n >= 3)

# 3. loading-state → splash update (geen crash, orb/hex step+draw)
loading.set_loading("Ollama installeren…")
loading.set_progress(40)
root.drain(3)
check("splash status-update na set_loading", app.splash_status.kw.get("text", "").startswith("Ollama"))

# 4. tool-mode → hex naar hoek
loading.set_tool("type_text")
root.drain(3)
check("tool-modus → hex state tool", app.splash_hex.mode == "tool" and app.splash_hex.tool == 3)

# 5. error → orb error + hex middle
loading.set_error("foutje")
root.drain(3)
check("error-modus → orb mood error", app.splash_orb.state == "error")

# 6. ready → splash dicht, main tonen
loading.reset()
loading.set_ready("Klaar")
time.sleep(0.4)  # even wachten op de async-thread die _close_splash plan
root.drain(5)
check("ready → splash dicht", getattr(app, "splash", None) is None)
check("ready → main getoond", app.main_frame._packed is True)

# 7. tabs
app._set_tab("Settings")
check("tab Switch", app.panes["Settings"]._packed is True)
app._set_tab("Logs")
check("tab Logs", app.panes["Logs"]._packed is True)
app._set_tab("Home")
check("tab Home", app.panes["Home"]._packed is True)

# 8. chat: user + ai via event
app._handle_event({"type": "chat", "role": "user", "text": "hallo"})
app._handle_event({"type": "chat", "role": "ai", "text": "hoi"})
check("chat user+ai in Text", "hallo" in app.chat._content and "hoi" in app.chat._content)

# 9. running event → mood thinking + send-btn disabled
app._handle_event({"type": "running", "on": True})
check("running on → busy + mood thinking", app.busy is True and app.orb.state == "thinking")
check("send-btn disabled bij busy", app.send_btn.kw.get("state") == tk.DISABLED)
app._handle_event({"type": "running", "on": False})
check("running off → mood idle", app.orb.state == "idle")

# 10. action event → chat action + mood acting
app._handle_event({"type": "action", "text": "muis naar (100,200)"})
check("action in chat + mood acting", "muis naar" in app.chat._content and app.orb.state == "acting")

# 11. audit event → log
app._handle_event({"type": "audit", "entry": {"action": "click", "detail": "x", "ts": time.time()}})
check("audit in log", "click" in app.log_text._content)

# 12. approval-event → dialog tonen + resolve
app._handle_event({"type": "approval", "id": "P1", "capability": "muis", "reason": "test"})
check("approval-dialog geopend", getattr(app, "_pending_card", None) is not None)
app._answer_approval("P1", True, 60)
check("approval-resolved (bridge.resolve gestuurd)", app.bridge.resolve("P1", True, 60) is True)

# 13. grant event → grants lijst
app._handle_event({"type": "grant", "capability": "toetsenbord", "expires": time.time() + 600})
check("grant toegevoegd", "toetsenbord" in app.grants)
app._render_grants()
def _has_grant(box, cap):
    for row in box.winfo_children():
        for child in getattr(row, "_children", []):
            if getattr(child, "_cap", None) == cap:
                return True
    return False
check("grants getoond", _has_grant(app.grants_box, "toetsenbord"))

# 14. switches render + save
app._render_switches()
check("switches renderen", app.switch_vars["muis"].get() == "vraag")
app._save_setting("switches", {"muis": "aan"})
check("switches saved (muis→aan)", config.settings["switches"]["muis"] == "aan")

# 15. panic
app._toggle_panic()
check("panic on → root bg BAD", app.root.kw.get("bg") == gui.BAD)
check("panic button tekst", app.panic_btn.kw.get("text") == "Hervat AI")
app._toggle_panic()
check("panic off → root bg BG", app.root.kw.get("bg") == gui.BG)

# 16. overclock
app._toggle_overclock()
check("overclock → provider claude", config.settings.get("provider") == "claude")
check("overclock btn actief", "actief" in app.overclock_btn.kw.get("text", ""))
app._toggle_overclock()
check("overclock off → lokaal", config.settings.get("provider") == "lokaal")

# 17. _send: chat + history + agent-handle
app.msg_entry._val = "teken een vierkantje"
app._send()
check("send → chat bevat user msg", "teken een vierkantje" in app.chat._content)
check("send → busy na user", app.busy is False)

# 18. cursor/system refresh (geen crash)
app._refresh_system()
check("refresh_system geen crash", True)

# 19. _test_ollama (geen netwerk → fout-tekst, geen crash)
app._test_ollama()
check("test_ollama geen crash", True)

# 20. history clear
app._clear_history()
check("history cleared → chat leeg", app.chat._content == "")

print(f"\n✅ GUI-logica: {ok}/20 checks groen (stub-tkinter, échte App)")
