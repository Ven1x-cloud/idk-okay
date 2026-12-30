"""Lokale web-server: chat, machtegingen, systeem-paneel, WebSocket-events.

Bindt op 0.0.0.0 zodat de Arena-preview werkt — prototype-only (zie README).
De AI krijgt dit kanaal nooit als tool; alleen jij (de browser) praat hier.
"""
import asyncio
import json
import os
import time
from pathlib import Path

import psutil
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, Response

from . import history as history_mod
from . import input_control, overlay
from . import loading as loading_mod
from . import ollama_auto
from .agent import agent
from .config import MOCK, settings, update_settings
from .permissions import perm, set_emit

STATIC = Path(__file__).resolve().parent / "static"
clients: set[WebSocket] = set()
_loop: dict = {}


def _overlay_status(ev: dict):
    """Vertaal een event naar korte cursor-status (denkt/beweegt/typt…)."""
    t = ev.get("type")
    if t == "running":
        return "denkt" if ev.get("on") else ""
    if t == "cursor":
        return "beweegt"
    if t == "action":
        txt = ev.get("text", "")
        if "type_text" in txt or "getypt" in txt:
            return "typt"
        if "mouse" in txt:
            return "beweegt"
        return "doet iets"
    if t == "chat":
        return "praat"
    if t == "panic":
        return "BEVROREN"
    return None


async def _ensure_ollama(on_msg, model: str) -> None:
    """Zelf-installatie in een aparte thread, met UI-events + laadscherm."""
    import threading

    def _run():
        try:
            await_ok = ollama_auto.ensure(model, on_msg)
            loading_mod.set_ready() if await_ok else None
        except Exception as e:
            loading_mod.set_error(f"Installatie mislukt: {e}")

    t = threading.Thread(target=_run, daemon=True)
    t.start()


def _map_install_msg(text: str) -> None:
    """Vertaal een Ollama-installatie-tekst naar een laadscherm-fase."""
    t = (text or "").lower()
    if "downloaden" in t or "model" in t:
        loading_mod.set_phase("model", "Model downloaden…")
    elif "installeren" in t or "installatie" in t or "ollama" in t:
        loading_mod.set_phase("ollama", "Ollama installeren…")
    elif "faalde" in t or "mislukt" in t or "niet ondersteund" in t:
        loading_mod.set_error(text)
    elif "klaar" in t:
        loading_mod.set_phase("ready", "Klaar")


async def emit(event: dict) -> None:
    st = _overlay_status(event)
    if st is not None:
        overlay.set_status(st)
    for ws in list(clients):
        try:
            await ws.send_json(event)
        except Exception:
            clients.discard(ws)


set_emit(emit)

app = FastAPI()


@app.on_event("startup")
async def _startup() -> None:
    _loop["loop"] = asyncio.get_running_loop()
    loading_mod.set_phase("boot")
    overlay.start()
    # Automatisch Ollama + model installeren (gebruiker hoeft niets te doen)
    if not MOCK and not ollama_auto.check_running():
        loop = _loop["loop"]

        def _msg(text):
            _map_install_msg(text)
            loop.call_soon_threadsafe(
                lambda t=text: asyncio.ensure_future(
                    emit({"type": "install", "msg": t,
                          "state": ollama_auto.state()})))
        loop.call_soon_threadsafe(
            lambda: asyncio.ensure_future(
                _ensure_ollama(_msg, settings["model"])))
    else:
        # Al draait of mock: meteen klaar voor de laadscherm-flow.
        loading_mod.set_ready()
    # Globale panic-hotkey (Windows): Ctrl+Alt+Shift+Q — buiten de AI om
    try:
        import keyboard

        def _press():
            async def _toggle():
                on = not perm.panic
                perm.set_panic(on)
                await emit({"type": "panic", "on": on})
                await perm.audit("panic", "hotkey" if on else "hotkey-release")

            _loop["loop"].call_soon_threadsafe(lambda: asyncio.ensure_future(_toggle()))

        keyboard.add_hotkey("ctrl+alt+shift+q", _press, suppress=False)
    except Exception:
        pass


@app.get("/")
async def index():
    # nooit cachen: de preview altijd de nieuwste versie tonen
    return Response(
        content=(STATIC / "index.html").read_bytes(),
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate",
                 "Pragma": "no-cache", "Expires": "0"},
    )


@app.get("/foggy-bg")
async def foggy_bg():
    """Experiment: foggy rainbow-flow achtergrond (zelfstandig bruikbaar)."""
    return Response(
        content=(STATIC / "foggy-bg.html").read_bytes(),
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate",
                 "Pragma": "no-cache", "Expires": "0"},
    )


@app.get("/loading")
async def loading_screen():
    """Het Uranium laadscherm: 6-hoek + vloeistof + laadbalk + status."""
    return Response(
        content=(STATIC / "loading.html").read_bytes(),
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate",
                 "Pragma": "no-cache", "Expires": "0"},
    )


@app.get("/api/loading")
async def api_loading():
    """Huidige laadscherm-status voor de vloeistof-logica."""
    return loading_mod.get()


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    try:
        await ws.send_json({
            "type": "status",
            "model": settings["model"],
            "mock": MOCK,
            "cursor_name": settings["cursor_name"],
            "cursor_color": settings["cursor_color"],
            "switches": settings["switches"],
            "panic": perm.panic,
            "overlay": overlay.is_running(),
            "provider": settings.get("provider", "lokaal"),
            "claude_model": settings.get("claude_model", ""),
            "cloud_key_set": bool(settings.get("claude_api_key", "").strip()),
            "apps_mode": settings.get("apps_mode", "all"),
            "selected_apps": settings.get("selected_apps", []),
        })
        for cap, exp in perm.grants.items():
            await ws.send_json({"type": "grant", "capability": cap, "expires": exp})
        while True:
            await ws.receive_text()  # ping/pong; commando's gaan via REST
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        clients.discard(ws)


@app.post("/api/message")
async def api_message(body: dict):
    text = str(body.get("text", "")).strip()
    if not text:
        return JSONResponse({"ok": False, "error": "lege bericht"}, 400)
    if agent.busy:
        return JSONResponse({"ok": False, "error": "AI is nog bezig"}, 409)
    asyncio.get_running_loop().create_task(agent.handle(text))
    return {"ok": True}


@app.post("/api/approval")
async def api_approval(body: dict):
    pid = str(body.get("id", ""))
    action = str(body.get("action", "deny"))
    seconds = int(body.get("seconds", 60))
    p = perm.pending.get(pid)
    ok = perm.resolve(pid, action, seconds)
    if ok and p:
        await perm.grant_event(p["cap"])
    await emit({"type": "approval_resolved", "id": pid, "ok": ok and action == "approve"})
    await perm.audit("besluit", f"{action} {p['cap'] if p else pid}")
    return {"ok": ok}


@app.post("/api/panic")
async def api_panic(body: dict | None = None):
    on = bool((body or {}).get("on", not perm.panic))
    perm.set_panic(on)
    await emit({"type": "panic", "on": on})
    await perm.audit("panic", "knop" if on else "vrijgegeven")
    return {"ok": True, "on": on}


@app.get("/api/settings")
async def api_get_settings():
    return {k: v for k, v in settings.items()}


@app.post("/api/settings")
async def api_post_settings(body: dict):
    update_settings(body)
    await emit({"type": "status", "model": settings["model"], "mock": MOCK,
                "cursor_name": settings["cursor_name"],
                "cursor_color": settings["cursor_color"],
                "switches": settings["switches"], "panic": perm.panic,
                "provider": settings.get("provider", "lokaal"),
                "claude_model": settings.get("claude_model", ""),
                "cloud_key_set": bool(settings.get("claude_api_key", "").strip()),
                "apps_mode": settings.get("apps_mode", "all"),
                "selected_apps": settings.get("selected_apps", [])})
    await emit({"type": "cursor", **_cursor_payload()})
    return {"ok": True}


def _cursor_payload() -> dict:
    x, y = input_control.position()
    w, h, ox, oy = input_control.screen_size()
    return {"x": x, "y": y, "w": w, "h": h, "ox": ox, "oy": oy}


@app.get("/api/ollama-check")
async def api_ollama_check():
    """Vertelt de gebruiker of Ollama draait en welke modellen er zijn."""
    import requests as req

    install = ollama_auto.state()
    try:
        s = req.Session()
        s.trust_env = False
        r = s.get(settings["ollama_url"].rstrip("/") + "/api/tags", timeout=4)
        models = [m.get("name", "?") for m in r.json().get("models", [])]
        return {"ok": True, "models": models, "install": install}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200], "install": install}


@app.get("/api/claude-check")
async def api_claude_check():
    """Test of de Claude-sleutel werkt (1 token, geen kosten van betekenis)."""
    import requests as req

    key = settings.get("claude_api_key", "").strip()
    if not key:
        return {"ok": False, "error": "Nog geen sleutel ingevuld."}
    try:
        s = req.Session()
        s.trust_env = False
        r = s.post(
            settings.get("claude_base_url", "https://api.anthropic.com").rstrip("/")
            + "/v1/messages",
            headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                     "content-type": "application/json"},
            json={"model": settings.get("claude_model", "claude-sonnet-5"),
                  "max_tokens": 1, "messages": [{"role": "user", "content": "ok"}]},
            timeout=20,
        )
        if r.status_code == 200:
            return {"ok": True, "model": settings.get("claude_model")}
        return {"ok": False, "error": f"HTTP {r.status_code}: {r.text[:160]}"}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}


@app.get("/api/audit")
async def api_audit(limit: int = 50):
    return {"entries": perm.audit_tail(limit)}


@app.get("/api/history")
async def api_history():
    """Chatgeschiedenis van de AI (oldest first)."""
    return {"messages": history_mod.load()}


@app.post("/api/history")
async def api_history_clear():
    """Wis de chatgeschiedenis."""
    history_mod.clear()
    await emit({"type": "history_cleared"})
    return {"ok": True}


@app.get("/api/system")
async def api_system():
    vm = psutil.virtual_memory()
    procs = []
    for p in psutil.process_iter(["pid", "name", "memory_info"]):
        try:
            info = p.info
            procs.append({"pid": info["pid"], "name": info["name"] or "?",
                          "rss": (info["memory_info"].rss if info["memory_info"] else 0)})
        except Exception:
            pass
    procs.sort(key=lambda x: -x["rss"])
    return {
        "total": vm.total, "available": vm.available, "percent": vm.percent,
        "processes": procs[:8],
    }


@app.post("/api/system/kill")
async def api_kill(body: dict):
    pid = int(body.get("pid", -1))
    if pid <= 0:
        return JSONResponse({"ok": False}, 400)
    try:
        p = psutil.Process(pid)
        name = p.name()
        p.kill()
        await perm.audit("process_kill", f"{name} ({pid})")
        return {"ok": True, "name": name}
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, 400)


def run(port: int = 8765) -> None:
    import uvicorn

    print(f"\n  ⚛️  Uranium — http://127.0.0.1:{port}")
    print(f"  model: {settings['model']}  mock: {MOCK}\n")
    uvicorn.run(app, host="0.0.0.0", port=port, log_level="warning")
