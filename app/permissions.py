"""Broker-lite: machtegingen, tijdsgebonden toestemmingen, audit-log, panic.

De AI krijgt hier géén directe API toe — alleen via de tools die de agent
aanbiedt, en elke input-tool loopt door ensure(). Zelf wijzigen kan hij niet:
er bestaat geen tool die dit module bereikt.
"""
import asyncio
import json
import time
import uuid
from pathlib import Path

from .config import settings

AUDIT_PATH = Path(__file__).resolve().parent.parent / "actions.jsonl"
APPROVAL_TIMEOUT = 120  # seconden wachten op jouw klik

_emit = None  # door bridge.py gezet
_loop = None  # asyncio-loop voor threadsafe resolve


def set_emit(fn) -> None:
    global _emit
    _emit = fn


def set_loop(loop) -> None:
    global _loop
    _loop = loop


async def emit(ev: dict) -> None:
    if _emit:
        result = _emit(ev)
        if asyncio.iscoroutine(result) or isinstance(result, asyncio.Future):
            await result


class Permissions:
    def __init__(self) -> None:
        self.grants: dict[str, float] = {}  # capability -> expiry (ts, None = oneindig)
        self.pending: dict[str, dict] = {}  # id -> {cap, reason, fut, default}
        self.panic = False

    # ---- panic -------------------------------------------------------
    def set_panic(self, on: bool) -> None:
        self.panic = on
        if on:
            self.grants.clear()
            for p in list(self.pending.values()):
                if not p["fut"].done():
                    p["fut"].set_result(False)
            self.pending.clear()

    # ---- toestemming -------------------------------------------------
    def _valid(self, cap: str) -> bool:
        exp = self.grants.get(cap)
        if exp is None:
            return False
        if exp != 0 and exp < time.time():
            del self.grants[cap]
            return False
        return True

    async def ensure(self, cap: str, reason: str, default_seconds: int = 60) -> bool:
        """Hoofdpoort: retourneert True alleen als de gebruiker het toestaat."""
        if self.panic:
            return False
        sw = settings["switches"].get(cap, "uit")
        if sw == "uit":
            await self.audit("geweigerd", f"{cap} staat uit ({reason})")
            return False
        if sw == "aan":
            return True
        # stand "vraag"
        if self._valid(cap):
            return True
        pid = uuid.uuid4().hex[:8]
        fut: asyncio.Future = asyncio.get_running_loop().create_future()
        self.pending[pid] = {"cap": cap, "reason": reason, "fut": fut, "default": default_seconds}
        await emit({"type": "approval", "id": pid, "capability": cap, "reason": reason})
        await self.audit("vraag", f"{cap}: {reason}")
        try:
            granted = await asyncio.wait_for(fut, APPROVAL_TIMEOUT)
        except asyncio.TimeoutError:
            self.pending.pop(pid, None)
            await emit({"type": "approval_resolved", "id": pid, "ok": False, "why": "timeout"})
            await self.audit("timeout", f"{cap}: geen antwoord ({reason})")
            return False
        return granted

    def resolve(self, pid: str, action: str, seconds: int = 60) -> bool:
        """Aangeroepen door de mens-UI (nooit door de AI)."""
        p = self.pending.pop(pid, None)
        if not p or p["fut"].done():
            return False
        if action == "approve":
            secs = max(5, int(seconds))
            self.grants[p["cap"]] = time.time() + secs
            p["fut"].set_result(True)
            return True
        p["fut"].set_result(False)
        return False

    def resolve_threadsafe(self, pid: str, ok: bool, seconds: int = 60) -> bool:
        """Resolveer een pending toestemming op de asyncio-thread.

        Aangeroepen door de GUI via bridge.resolve() (die dit via
        call_soon_threadsafe op de juiste thread zet).
        """
        p = self.pending.pop(pid, None)
        if not p or p["fut"].done():
            return False
        if ok:
            secs = max(5, int(seconds))
            self.grants[p["cap"]] = time.time() + secs
            p["fut"].set_result(True)
            return True
        p["fut"].set_result(False)
        return False

    async def grant_event(self, cap: str) -> None:
        exp = self.grants.get(cap)
        await emit({"type": "grant", "capability": cap, "expires": exp if exp else None})
        await self.audit("toegestaan", f"{cap}")

    def revoke(self, cap: str) -> None:
        self.grants.pop(cap, None)

    # ---- audit (append-only, AI kan niet schrijven/verwijderen) -------
    async def audit(self, action: str, detail: str) -> None:
        entry = {"ts": round(time.time(), 2), "action": action, "detail": detail}
        try:
            with open(AUDIT_PATH, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except Exception:
            pass
        await emit({"type": "audit", "entry": entry})

    def audit_tail(self, n: int = 50) -> list:
        if not AUDIT_PATH.exists():
            return []
        lines = AUDIT_PATH.read_text("utf-8", errors="replace").splitlines()[-n:]
        out = []
        for ln in lines:
            try:
                out.append(json.loads(ln))
            except Exception:
                pass
        return list(reversed(out))


perm = Permissions()
