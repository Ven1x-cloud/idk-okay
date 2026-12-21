#!/usr/bin/env python3
"""Entry point voor de AI-muis app."""
import os
import sys
import threading
import webbrowser

PORT = int(os.environ.get("PORT", "8765"))


def main() -> None:
    if "--no-browser" not in sys.argv:
        threading.Timer(
            1.8, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}")
        ).start()
    from app.server import run

    run(PORT)


if __name__ == "__main__":
    main()
