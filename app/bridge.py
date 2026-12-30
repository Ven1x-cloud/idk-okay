"""Brug tussen de asyncio-agent-thread en de tkinter-GUI.

De agent draait in een achtergrond-asyncio-thread; de GUI in de hoofdthread.
- emit(): van agent -> queue, de GUI pollt deze en teken bij.
- resolve(): van GUI -> agent, resolveert een pending toestemming-future op
  de juiste (asyncio) thread via call_soon_threadsafe.
"""
import asyncio
import queue


class Bridge:
    def __init__(self):
        self.queue: queue.Queue = queue.Queue()
        self.loop: asyncio.AbstractEventLoop | None = None

    def set_loop(self, loop):
        self.loop = loop

    def emit(self, event: dict):
        """Van agent-thread naar GUI: zet een event op de queue.

        Sync: het is een thread-safe queue.put, dus geen await nodig —
        zowel de asyncio-agent-thread als de GUI-thread kunnen het roepen.
        """
        self.queue.put(dict(event))

    def resolve(self, pid: str, ok: bool, seconds: int = 60):
        """Van GUI-thread naar agent: resolveer een toestemming-future."""
        if self.loop is None:
            return False
        # De future ligt op de asyncio-thread; resolveer veilig daar.
        self.loop.call_soon_threadsafe(self._resolve_now, pid, ok, seconds)
        return True

    def _resolve_now(self, pid, ok, seconds):
        # Uitgevoerd op de asyncio-thread (via call_soon_threadsafe).
        from .permissions import perm

        perm.resolve_threadsafe(pid, ok, seconds)
