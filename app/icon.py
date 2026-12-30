"""Uranium-icoon generator — pure-stdlib PNG→ICO (geen PIL nodig).

Maakt het orb-icoon (geel bol op donker achtergrond) dat gebruikt wordt voor
het bureaublad-shortcut. Werkt op Windows (.ico) en Linux (.png).
"""
import struct
import zlib


def _png(width: int, height: int, pixels) -> bytes:
    """pixels: lijst van rijen, iedere rij = lijst van (r,g,b,a)."""
    raw = bytearray()
    for row in pixels:
        raw.append(0)  # filter-byte per rij
        for (r, g, b, a) in row:
            raw += bytes((r, g, b, a))

    def chunk(typ: bytes, data: bytes) -> bytes:
        c = struct.pack(">I", len(data)) + typ + data
        c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)  # RGBA
    sig = b"\x89PNG\r\n\x1a\n"
    return sig + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw))) \
        + chunk(b"IEND", b"")


def _draw(size: int = 64):
    """Teken het orb-icoon: donker achtergrond + geel bol + ring."""
    px = []
    cx = cy = size // 2
    r_orb = size * 0.30
    r_ring = size * 0.42
    for y in range(size):
        row = []
        for x in range(size):
            dx, dy = x - cx, y - cy
            d = (dx * dx + dy * dy) ** 0.5
            if d <= r_orb:
                row.append((255, 210, 74, 255))      # orb (geel)
            elif d <= r_ring:
                alpha = int(255 * (1 - (d - r_orb) / (r_ring - r_orb)))
                row.append((255, 210, 74, alpha))    # ring met fade
            else:
                row.append((5, 6, 7, 255))            # donker achtergrond
        px.append(row)
    return px


def make_ico(path: str, size: int = 64) -> None:
    """Schrijf een .ico (bevat een PNG) naar path."""
    png = _png(size, size, _draw(size))
    header = struct.pack("<HHH", 0, 1, 1)  # reserved, type=icon, count=1
    entry = struct.pack("<BBBBHHII", size, size, 0, 0, 1, 32, len(png), 6 + 16)
    with open(path, "wb") as f:
        f.write(header + entry + png)


def make_png(path: str, size: int = 64) -> None:
    """Schrijf een .png naar path."""
    with open(path, "wb") as f:
        f.write(_png(size, size, _draw(size)))


def icon_path(root, os_name: str) -> str:
    """Kies het juiste icoonpad voor het platform."""
    from pathlib import Path
    r = Path(root)
    if os_name == "nt":
        return str(r / "uranium.ico")
    return str(r / "uranium.png")


def ensure_icon(root, os_name: str) -> str:
    """Maak het icoon als dat nog niet bestaat; geef het pad terug."""
    path = icon_path(root, os_name)
    from pathlib import Path
    p = Path(path)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        if os_name == "nt":
            make_ico(path)
        else:
            make_png(path)
    return path
