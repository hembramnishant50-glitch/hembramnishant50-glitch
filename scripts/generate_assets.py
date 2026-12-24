#!/usr/bin/env python3
"""Generate crisp, self-contained 16-bit pixel-art SVGs for Nishant's GitHub profile.

Every glyph and sprite is emitted as exact integer <rect> pixels with
shape-rendering="crispEdges" so GitHub's image proxy renders true pixel art
without relying on external fonts or third-party badge services.
"""
from __future__ import annotations

import html
import json
import math
import random
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "profile_stats.json"
ASSETS = ROOT / "assets"

# ---------------------------------------------------------------------------
# Palette: Deep Midnight Tokyo Night x Catppuccin Mocha Neon Pastel
# ---------------------------------------------------------------------------
C = {
    "void": "#090a12",
    "bg0": "#0e0f1c",
    "bg1": "#151629",
    "bg2": "#1c1e36",
    "slot": "#232542",
    "slot_hi": "#303357",
    "border_dark": "#07070d",
    "border_mid": "#453e6e",
    "border_hi": "#9b7de8",
    "mauve": "#cba6f7",
    "pink": "#f5c2e7",
    "rose": "#f2cdcd",
    "coral": "#f38ba8",
    "copper": "#fab387",
    "gold": "#f9e2af",
    "mint": "#a6e3a1",
    "teal": "#94e2d5",
    "cyan": "#89dceb",
    "sky": "#89b4fa",
    "lavender": "#b4befe",
    "text": "#f1f3ff",
    "subtext": "#b8bdd9",
    "muted": "#7d82a6",
    "dim": "#4e5273",
}

# ---------------------------------------------------------------------------
# 5x7 Bitmap Pixel Font (all uppercase + digits + punctuation)
# ---------------------------------------------------------------------------
FONT_5X7: dict[str, list[str]] = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
    ".": ["000", "000", "000", "000", "000", "010", "010"],
    ",": ["000", "000", "000", "000", "010", "010", "100"],
    ":": ["000", "010", "010", "000", "010", "010", "000"],
    "!": ["010", "010", "010", "010", "010", "000", "010"],
    "?": ["01110", "10001", "00010", "00100", "00100", "00000", "00100"],
    "-": ["0000", "0000", "0000", "1111", "0000", "0000", "0000"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "'": ["010", "010", "100", "000", "000", "000", "000"],
    '"': ["01010", "01010", "00000", "00000", "00000", "00000", "00000"],
    ">": ["1000", "0100", "0010", "0001", "0010", "0100", "1000"],
    "<": ["0001", "0010", "0100", "1000", "0100", "0010", "0001"],
    "*": ["00000", "00100", "10101", "01110", "10101", "00100", "00000"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "#": ["01010", "11111", "01010", "01010", "11111", "01010", "00000"],
    "(": ["0010", "0100", "0100", "0100", "0100", "0100", "0010"],
    ")": ["0100", "0010", "0010", "0010", "0010", "0010", "0100"],
    "=": ["0000", "0000", "1111", "0000", "1111", "0000", "0000"],
    "@": ["01110", "10001", "10111", "10101", "10111", "10000", "01110"],
}


def glyph_width(ch: str) -> int:
    return len(FONT_5X7.get(ch.upper(), FONT_5X7["?"])[0])


def text_width(text: str, scale: int = 2, gap: int = 1) -> int:
    if not text:
        return 0
    total = sum(glyph_width(ch) for ch in text) + gap * (len(text) - 1)
    return total * scale


def rect(x: int | float, y: int | float, w: int | float, h: int | float, fill: str, extra: str = "") -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def pixel_text(
    x: int,
    y: int,
    text: str,
    scale: int = 2,
    color: str | list[str] = "#f1f3ff",
    shadow: str | None = None,
    shadow_offset: tuple[int, int] = (1, 1),
    gap: int = 1,
    center_w: int | None = None,
    opacity: float | None = None,
) -> str:
    """Emit crisp run-length merged pixel text. Supports per-row gradient colors."""
    if center_w is not None:
        x = x + (center_w - text_width(text, scale, gap)) // 2

    def render_layer(ox: int, oy: int, col: str | list[str]) -> list[str]:
        parts: list[str] = []
        cx = ox
        for ch in text.upper():
            rows = FONT_5X7.get(ch, FONT_5X7["?"])
            for r_idx, row in enumerate(rows):
                fill = col[r_idx % len(col)] if isinstance(col, list) else col
                c = 0
                n = len(row)
                while c < n:
                    if row[c] == "1":
                        start = c
                        while c < n and row[c] == "1":
                            c += 1
                        parts.append(
                            rect(cx + start * scale, oy + r_idx * scale, (c - start) * scale, scale, fill)
                        )
                    else:
                        c += 1
            cx += (len(rows[0]) + gap) * scale
        return parts

    op = f' opacity="{opacity}"' if opacity is not None else ""
    out: list[str] = []
    if shadow:
        sx, sy = shadow_offset
        out.append(f'<g shape-rendering="crispEdges"{op}>')
        out.extend(render_layer(x + sx * scale, y + sy * scale, shadow))
        out.extend(render_layer(x, y, color))
        out.append("</g>")
    else:
        out.append(f'<g shape-rendering="crispEdges"{op}>')
        out.extend(render_layer(x, y, color))
        out.append("</g>")
    return "".join(out)


def draw_sprite(
    grid: list[str],
    palette: dict[str, str],
    x: int,
    y: int,
    scale: int = 2,
    flip_x: bool = False,
) -> str:
    """Render an ASCII pixel sprite with horizontal run-length merging."""
    parts: list[str] = []
    for ry, row in enumerate(grid):
        r = row[::-1] if flip_x else row
        c = 0
        n = len(r)
        while c < n:
            ch = r[c]
            if ch in palette:
                col = palette[ch]
                start = c
                while c < n and r[c] == ch:
                    c += 1
                parts.append(rect(x + start * scale, y + ry * scale, (c - start) * scale, scale, col))
            else:
                c += 1
    return f'<g shape-rendering="crispEdges">{"".join(parts)}</g>'


def rpg_window(
    x: int,
    y: int,
    w: int,
    h: int,
    bg: str = C["bg1"],
    outer: str = C["void"],
    border: str = C["border_hi"],
    inner: str = C["border_mid"],
    rivet: str | None = C["gold"],
    px: int = 2,
    shadow: bool = False,
) -> str:
    """Crisp 16-bit beveled RPG menu window with pixel-clipped corners & rivets."""
    out: list[str] = []
    if shadow:
        out.append(rect(x + px * 2, y + px * 2, w - px * 2, h - px * 2, "#05050a", ' opacity="0.65"'))
    # Outer dark border (clipped corners)
    out.append(rect(x + px, y, w - px * 2, h, outer))
    out.append(rect(x, y + px, w, h - px * 2, outer))
    # Main luminous border
    out.append(rect(x + px * 2, y + px, w - px * 4, h - px * 2, border))
    out.append(rect(x + px, y + px * 2, w - px * 2, h - px * 4, border))
    # Darker lower/right bevel inside border
    out.append(rect(x + px * 2, y + h - px * 2, w - px * 4, px, inner))
    out.append(rect(x + w - px * 2, y + px * 2, px, h - px * 4, inner))
    # Inner dark recess
    out.append(rect(x + px * 2, y + px * 2, w - px * 4, h - px * 4, outer))
    # Panel fill
    out.append(rect(x + px * 3, y + px * 3, w - px * 6, h - px * 6, bg))
    # Subtle top inner highlight line
    out.append(rect(x + px * 4, y + px * 3, w - px * 8, px, inner, ' opacity="0.55"'))
    # Corner rivets
    if rivet:
        rx1, ry1 = x + px * 4, y + px * 4
        rx2, ry2 = x + w - px * 5, y + h - px * 5
        out.append(rect(rx1, ry1, px, px, rivet))
        out.append(rect(rx2, ry1, px, px, rivet))
        out.append(rect(rx1, ry2, px, px, rivet))
        out.append(rect(rx2, ry2, px, px, rivet))
    return "".join(out)


def svg_wrap(w: int, h: int, body: str, title: str = "") -> str:
    t = f"<title>{html.escape(title)}</title>" if title else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" shape-rendering="crispEdges">\n{t}\n{body}\n</svg>\n'
    )


def dither_rect(x: int, y: int, w: int, h: int, stops: list[str], cell: int = 4) -> str:
    """Genuine 4x4 Bayer ordered pixel dithering gradient."""
    bayer = [
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ]
    n_stops = len(stops)
    rows = h // cell
    cols = w // cell
    parts: list[str] = [rect(x, y, w, h, stops[0])]
    # Group pixels by color for compact SVG
    by_color: dict[str, list[tuple[int, int]]] = {s: [] for s in stops[1:]}
    for ry in range(rows):
        t = ry / max(rows - 1, 1) * (n_stops - 1)
        idx = min(int(t), n_stops - 2)
        frac = t - idx
        c_hi = stops[idx + 1]
        for rx in range(cols):
            if frac > bayer[ry & 3][rx & 3] / 16.0:
                by_color[c_hi].append((rx, ry))
            elif idx > 0:
                by_color[stops[idx]].append((rx, ry))
    # Fill base bands + dither runs
    for ry in range(rows):
        t = ry / max(rows - 1, 1) * (n_stops - 1)
        idx = min(int(t), n_stops - 2)
        if idx > 0:
            parts.append(rect(x, y + ry * cell, w, cell, stops[idx]))
    # Recompute clean upper-stop dither overlay
    parts = []
    for ry in range(rows):
        t = ry / max(rows - 1, 1) * (n_stops - 1)
        idx = min(int(t), n_stops - 2)
        frac = t - idx
        c_lo = stops[idx]
        c_hi = stops[idx + 1]
        parts.append(rect(x, y + ry * cell, w, cell, c_lo))
        if frac <= 0.01:
            continue
        if frac >= 0.99:
            parts.append(rect(x, y + ry * cell, w, cell, c_hi))
            continue
        rx = 0
        while rx < cols:
            if frac > bayer[ry & 3][rx & 3] / 16.0:
                start = rx
                while rx < cols and frac > bayer[ry & 3][rx & 3] / 16.0:
                    rx += 1
                parts.append(rect(x + start * cell, y + ry * cell, (rx - start) * cell, cell, c_hi))
            else:
                rx += 1
    return "".join(parts)


# ---------------------------------------------------------------------------
# Hand-crafted Pixel Sprites
# ---------------------------------------------------------------------------
ICON_STAR = [
    "...1...",
    "...1...",
    "1111111",
    ".11211.",
    ".11111.",
    "11...11",
    "1.....1",
]
ICON_HEART = [
    ".11.11.",
    "1211111",
    "1111111",
    "1111111",
    ".11111.",
    "..111..",
    "...1...",
]
ICON_FORK = [
    "11...11",
    "11...11",
    ".1...1.",
    ".11111.",
    "...1...",
    "...1...",
    "..111..",
]
ICON_BOOK = [
    "111111.",
    "1222211",
    "1211211",
    "1222211",
    "1211211",
    "1222211",
    "1111111",
]
ICON_BOLT = [
    "...111.",
    "..111..",
    ".111...",
    "111111.",
    "...11..",
    "..11...",
    ".1.....",
]
ICON_USER = [
    "..111..",
    ".12221.",
    ".11111.",
    "..111..",
    ".11111.",
    "1111111",
    "1111111",
]
ICON_DIAMOND = [
    "..1..",
    ".121.",
    "12221",
    ".121.",
    "..1..",
]

# Hero / Footer Sprites
SPRITE_CODER = [
    "......oooooooo......",
    "....ooHHHHHHHHoo....",
    "...oHHhhhhhhhhHHo...",
    "..oHHhHHHHHHHHhHHo..",
    "..oHHhOOOOOOOOoHHo..",
    "..oHHoOEEEEEEOoHHo..",
    "..oHHoOECeeECOoHHo..",
    "..oHHoOEEEEEEOoHHo..",
    "..oHHoOOOOOOOOoHHo..",
    "...oHHhOOOOOOhHHo...",
    "....ooGGGGGGGGoo....",
    "...oMMmGGGGGGmMMo...",
    "..oMMmGGgPPgGGmMMo..",
    "..oMMmGGgPPgGGmMMo..",
    ".oMMmmGGggggGGmmMMo.",
    ".oSSooGGmmmmGGooSSo.",
    "..oo.oGGmmmmGGo.oo..",
    ".....oBBBBBBBBo.....",
    ".....oBBooooBBo.....",
    ".....oBBo..oBBo.....",
    "....ooBBo..oBBoo....",
    "....ooooo..ooooo....",
]

SPRITE_CODER_BLINK = list(SPRITE_CODER)
SPRITE_CODER_BLINK[6] = "..oHHoOEeeeeEOoHHo.."

SPRITE_MINI_TUX_CRT = [
    ".oooooooooo.",
    "oGGGGGGGGGG.",
    "oGCCCCCCCCGo",
    "oGCcCCCCcCGo",
    "oGCccCCCCCG.",
    "oGCCCCCCCCGo",
    "oGGGGGGGGGG.",
    ".oooMMMMooo.",
    "....oMMo....",
    "..oooooooo..",
]

SPRITE_CAT_SIT = [
    "o..o......o.",
    "oWWo......Wo",
    "oWWWo....oWo",
    "oWWWWooooWo.",
    "oWCWWWWWCo..",
    "oWWWWWWWWo..",
    ".oWPPWWWo...",
    ".oWWWWWWo...",
    ".oWWWWWWo...",
    "..oo..oo....",
]

SPRITE_CAT_SLEEP = [
    "............",
    "...o..o.....",
    "..oWWooWooo.",
    ".oWWCWWWWWWo",
    "oWWWWWWWWWWo",
    "oWWWWWWWWWWo",
    ".oooooooooo.",
]

SPRITE_CAMPFIRE = [
    "....Y....",
    "...YOY...",
    "..YOFOY..",
    ".YOFFOY..",
    ".OFRFFO..",
    ".ORRRRO..",
    "oBBBBBBBo",
    "obBbbBBbo",
]

SPRITE_PINE = [
    "....G....",
    "...GgG...",
    "..GGgGG..",
    "...GgG...",
    "..GGgGG..",
    ".GGgggGG.",
    "..GGgGG..",
    ".GGgggGG.",
    "GGgggggGG",
    "...BBB...",
    "...BBB...",
]

SPRITE_TORII = [
    "RrrrrrrrrrrrR",
    ".RRRRRRRRRRR.",
    "..R..RRR..R..",
    ".RRRRRRRRRRR.",
    "..R.......R..",
    "..R.......R..",
    "..R.......R..",
    "..R.......R..",
]

# 12x12 Loadout Icons
LOADOUT_ICONS: dict[str, tuple[list[str], dict[str, str]]] = {
    "ARCH": (
        [
            ".....11.....",
            ".....11.....",
            "....1221....",
            "....1211....",
            "...112211...",
            "...122211...",
            "..11222211..",
            "..12211221..",
            ".1121..1211.",
            ".1221..1221.",
            "111......111",
            "11........11",
        ],
        {"1": C["sky"], "2": C["cyan"]},
    ),
    "HYPRLAND": (
        [
            "111111111111",
            "122221333331",
            "122221333331",
            "122221333331",
            "122221333331",
            "122221111111",
            "122221444441",
            "122221444441",
            "122221444441",
            "122221444441",
            "122221444441",
            "111111111111",
        ],
        {"1": C["void"], "2": C["cyan"], "3": C["pink"], "4": C["mauve"]},
    ),
    "OMARCHY": (
        [
            "...111111...",
            "..12222221..",
            ".1223333221.",
            "122333333221",
            "122311113221",
            "122314413221",
            "122314413221",
            "122311113221",
            "122333333221",
            ".1223333221.",
            "..12222221..",
            "...111111...",
        ],
        {"1": C["mauve"], "2": C["pink"], "3": C["bg2"], "4": C["gold"]},
    ),
    "NEOVIM": (
        [
            ".111....222.",
            ".1111...222.",
            ".11311..222.",
            ".113311.222.",
            ".11.3311222.",
            ".11..331222.",
            ".11...33222.",
            ".11....3222.",
            ".11.....222.",
            ".11.....222.",
            ".11......22.",
            ".11......22.",
        ],
        {"1": C["mint"], "2": C["sky"], "3": C["teal"]},
    ),
    "SHELL": (
        [
            "111111111111",
            "122222222221",
            "123322222221",
            "122332222221",
            "122233222221",
            "122332222221",
            "123322222221",
            "122224444221",
            "122222222221",
            "122222222221",
            "122222222221",
            "111111111111",
        ],
        {"1": C["dim"], "2": C["void"], "3": C["mint"], "4": C["gold"]},
    ),
    "KITTY": (
        [
            ".11......11.",
            ".121....121.",
            ".1221111221.",
            ".1222222221.",
            ".1233223321.",
            ".1222222221.",
            ".1222442221.",
            "112222222211",
            ".1222222221.",
            "..12222221..",
            "...111111...",
            "............",
        ],
        {"1": C["void"], "2": C["copper"], "3": C["cyan"], "4": C["pink"]},
    ),
    "TS": (
        [
            "111111111111",
            "111111111111",
            "111111111111",
            "111111111111",
            "122222122221",
            "111211121111",
            "111211122221",
            "111211111121",
            "111211122221",
            "111111111111",
            "111111111111",
            "111111111111",
        ],
        {"1": "#3178c6", "2": C["text"]},
    ),
    "QML": (
        [
            "...111111...",
            "..12222221..",
            ".1211111121.",
            "121222222121",
            "121233332121",
            "121234432121",
            "121234432121",
            "121233332121",
            "121222222121",
            ".1211111121.",
            "..12222221..",
            "...111111...",
        ],
        {"1": "#44a51c", "2": C["mint"], "3": C["bg2"], "4": C["gold"]},
    ),
    "KOTLIN": (
        [
            "111111111111",
            "111111111121",
            "111111111221",
            "111111112221",
            "111111122221",
            "333333222221",
            "333333322221",
            "333333332221",
            "333333333221",
            "333333333321",
            "333333333331",
            "333333333331",
        ],
        {"1": C["mauve"], "2": C["bg1"], "3": C["coral"]},
    ),
    "PYTHON": (
        [
            "...111111...",
            "..11311111..",
            "..11111111..",
            "11111111....",
            "11111111222.",
            "111111222222",
            "111122222222",
            ".11122222222",
            "....22222222",
            "..22222222..",
            "..22222322..",
            "...222222...",
        ],
        {"1": C["sky"], "2": C["gold"], "3": C["void"]},
    ),
    "RUST": (
        [
            "....1..1....",
            "..1.1111.1..",
            ".1112222111.",
            "..12111121..",
            "112122221211",
            ".1212332121.",
            ".1212332121.",
            "112122221211",
            "..12111121..",
            ".1112222111.",
            "..1.1111.1..",
            "....1..1....",
        ],
        {"1": C["copper"], "2": C["gold"], "3": C["bg1"]},
    ),
    "LUA": (
        [
            "....1111..22",
            "..1111111.22",
            ".111111111..",
            ".1111122111.",
            "111111221111",
            "111111111111",
            "111111111111",
            "111111111111",
            ".1111111111.",
            ".1111111111.",
            "..11111111..",
            "....1111....",
        ],
        {"1": C["sky"], "2": C["text"]},
    ),
}

# 14x14 Quest Card Icons
QUEST_ICONS: dict[str, tuple[list[str], dict[str, str]]] = {
    "coppernight": (
        [
            ".....1111.....",
            "...1122211..3.",
            "..122221...333",
            ".122211.....3.",
            ".12211........",
            "12221.........",
            "12221.........",
            "12221......4..",
            ".122211...444.",
            ".1222211...4..",
            "..12222211....",
            "...112222211..",
            ".....111111...",
            "..............",
        ],
        {"1": C["copper"], "2": C["gold"], "3": C["pink"], "4": C["mauve"]},
    ),
    "macchiato": (
        [
            "...1..1..1....",
            "..1..1..1.....",
            "...1..1..1....",
            "..............",
            ".2222222222...",
            ".233333333222.",
            ".2344444432.2.",
            ".2333333332.2.",
            ".233333333222.",
            ".2333333332...",
            "..23333332....",
            "...222222.....",
            ".5555555555...",
            "..............",
        ],
        {"1": C["pink"], "2": C["lavender"], "3": C["mauve"], "4": C["text"], "5": C["border_mid"]},
    ),
    "lavender": (
        [
            ".....1111.....",
            "....122221....",
            "....123321....",
            ".111.1221.111.",
            "12221.44.12221",
            "12321444412321",
            ".111.4444.111.",
            "12321.44.12321",
            "12221.55.12221",
            ".111..55..111.",
            "......55.66...",
            ".....65566....",
            "......55......",
            "..............",
        ],
        {"1": C["mauve"], "2": C["pink"], "3": C["text"], "4": C["gold"], "5": C["mint"], "6": C["teal"]},
    ),
    "ronin": (
        [
            "..........111.",
            ".........1221.",
            "........1221..",
            ".......1221...",
            "......1221....",
            ".....1221.....",
            "....1221......",
            "..33221.......",
            "..3443........",
            ".34543........",
            "34543.........",
            "3443..........",
            ".33...........",
            "..............",
        ],
        {"1": C["cyan"], "2": C["text"], "3": C["coral"], "4": C["mauve"], "5": C["gold"]},
    ),
    "metaclean": (
        [
            "..1111111111..",
            ".122222222221.",
            ".123333333321.",
            ".123.4444.321.",
            ".123.4..4.321.",
            ".123.4..4.321.",
            ".123444444321.",
            ".123445544321.",
            "..1244554421..",
            "..1244444421..",
            "...12333321...",
            "....122221....",
            ".....1111.....",
            "..............",
        ],
        {"1": C["mint"], "2": C["teal"], "3": C["bg1"], "4": C["gold"], "5": C["void"]},
    ),
    "eyecare": (
        [
            "..............",
            "..............",
            "...11111111...",
            "..1222222221..",
            ".122334433221.",
            "12233455433221",
            "12234565433221",
            "12234555433221",
            ".122334433221.",
            "..1222222221..",
            "...11111111...",
            "......77......",
            "..............",
            "..............",
        ],
        {
            "1": C["cyan"],
            "2": C["sky"],
            "3": C["text"],
            "4": C["mauve"],
            "5": C["void"],
            "6": C["pink"],
            "7": C["mint"],
        },
    ),
}


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------
def make_hero(stats: dict) -> str:
    W, H = 900, 270
    rng = random.Random(42)
    b: list[str] = []

    # 1. Night sky Bayer dither gradient
    b.append(
        dither_rect(
            0,
            0,
            W,
            H,
            ["#0b0c18", "#121329", "#1b1838", "#271d45", "#3a2554", "#4f2e5d"],
            cell=6,
        )
    )

    # 2. Twinkling pixel stars
    star_colors = [C["text"], C["pink"], C["cyan"], C["gold"], C["mauve"]]
    for i in range(44):
        sx = rng.randint(18, W - 24)
        sy = rng.randint(16, 150)
        if 250 < sx < 650 and 55 < sy < 175:
            continue
        col = star_colors[i % len(star_colors)]
        dur = f"{rng.uniform(1.8, 4.4):.1f}s"
        begin = f"{rng.uniform(0, 3.0):.1f}s"
        if i % 6 == 0:
            # 4-point pixel sparkle
            b.append(
                f'<g shape-rendering="crispEdges">'
                f'{rect(sx, sy - 4, 2, 10, col)}'
                f'{rect(sx - 4, sy, 10, 2, col)}'
                f'<animate attributeName="opacity" values="0.25;1;0.35;0.9;0.25" dur="{dur}" begin="{begin}" repeatCount="indefinite"/>'
                f"</g>"
            )
        else:
            sz = 4 if i % 4 == 0 else 2
            b.append(
                f'{rect(sx, sy, sz, sz, col)}'
                .replace(
                    "/>",
                    f'><animate attributeName="opacity" values="0.2;1;0.2" dur="{dur}" begin="{begin}" repeatCount="indefinite"/></rect>',
                )
            )

    # 3. Animated shooting pixel star
    b.append(
        f'<g shape-rendering="crispEdges" opacity="0">'
        f'{rect(0, 0, 4, 4, C["text"])}'
        f'{rect(-6, -3, 6, 3, C["cyan"])}'
        f'{rect(-14, -6, 8, 2, C["mauve"])}'
        f'{rect(-22, -9, 8, 2, C["pink"], " opacity=\"0.6\"")}'
        f'<animateMotion path="M120,28 L480,118" dur="7s" begin="1.2s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.1;0.14;0.28;0.34;1" dur="7s" begin="1.2s" repeatCount="indefinite"/>'
        f"</g>"
    )

    # 4. Crescent pixel moon with stepped glow
    mx, my = 768, 42
    b.append(rect(mx - 12, my - 10, 60, 60, "#4e3c6b", ' opacity="0.28"'))
    b.append(rect(mx - 6, my - 4, 48, 48, "#6f5091", ' opacity="0.32"'))
    moon = [
        "...11111...",
        "..1122211..",
        ".122221....",
        ".12221.....",
        "12221......",
        "12221......",
        "122221.....",
        ".1222211...",
        ".112222211.",
        "..11222221.",
        "...111111..",
    ]
    b.append(draw_sprite(moon, {"1": C["gold"], "2": "#fff8d6"}, mx, my, scale=4))

    # 5. Soft pixel clouds (subtle horizontal drift)
    cloud = [
        "....11111.....",
        "..112222211...",
        ".122222222211.",
        "12222222222221",
        "11111111111111",
    ]
    b.append(
        f'<g opacity="0.38">{draw_sprite(cloud, {"1": "#453369", "2": "#654a8a"}, 70, 52, scale=4)}'
        f'<animateTransform attributeName="transform" type="translate" values="0,0;18,0;0,0" dur="14s" repeatCount="indefinite"/></g>'
    )
    b.append(
        f'<g opacity="0.28">{draw_sprite(cloud, {"1": "#453369", "2": "#5f437f"}, 580, 74, scale=3)}'
        f'<animateTransform attributeName="transform" type="translate" values="0,0;-16,0;0,0" dur="16s" repeatCount="indefinite"/></g>'
    )

    # 6. Far parallax mountains
    far_ridge = [
        (0, 178, 120), (80, 162, 110), (150, 148, 95), (210, 166, 130),
        (320, 176, 160), (460, 168, 140), (570, 152, 120), (650, 138, 90),
        (710, 154, 110), (790, 168, 110),
    ]
    for fx, fy, fw in far_ridge:
        steps = 4
        for s in range(steps):
            pad = s * 10
            b.append(rect(fx - pad, fy + s * 10, fw + pad * 2, H - (fy + s * 10), "#211938"))

    # Distant pixel torii gate on right mountain ridge
    b.append(
        draw_sprite(
            SPRITE_TORII,
            {"R": "#a8446c", "r": "#d45d87"},
            710,
            122,
            scale=4,
        )
    )

    # 7. Mid pixel skyline with glowing windows
    city_blocks = [
        (30, 186, 36), (72, 174, 28), (108, 192, 42), (160, 182, 32),
        (694, 180, 34), (736, 170, 40), (784, 184, 30), (822, 176, 44),
    ]
    win_cols = [C["gold"], C["copper"], C["pink"], C["cyan"]]
    for idx, (bx, by, bw) in enumerate(city_blocks):
        b.append(rect(bx, by, bw, H - by, "#141326"))
        b.append(rect(bx, by, bw, 2, "#322b52"))
        for wy in range(by + 8, 214, 10):
            for wx in range(bx + 6, bx + bw - 8, 10):
                if rng.random() > 0.35:
                    wcol = win_cols[(idx + wx + wy) % len(win_cols)]
                    b.append(rect(wx, wy, 4, 4, wcol, ' opacity="0.8"'))

    # 8. Foreground grassy night ledge
    b.append(rect(0, 216, W, 6, "#2c4c57"))
    b.append(rect(0, 222, W, 6, "#1f3745"))
    b.append(rect(0, 228, W, H - 228, "#121526"))
    # Tiled soil blocks
    for tx in range(0, W, 24):
        b.append(rect(tx + 2, 232, 20, 10, "#191c33"))
        b.append(rect(tx + 12, 246, 20, 10, "#16182c"))
    # Grass tufts & tiny flowers
    for tx in range(14, W - 20, 28):
        b.append(rect(tx, 212, 4, 4, "#3e6e72"))
        if tx % 56 == 14:
            fcol = C["pink"] if (tx // 56) % 2 == 0 else C["mauve"]
            b.append(rect(tx + 8, 212, 4, 4, fcol))

    # 9. Left ledge props: pixel pine trees + glowing terminal CRT
    b.append(draw_sprite(SPRITE_PINE, {"G": "#1a3540", "g": "#2b5961", "B": "#2b202a"}, 24, 174, scale=4))
    b.append(draw_sprite(SPRITE_PINE, {"G": "#1d3d4a", "g": "#376d73", "B": "#2b202a"}, 66, 182, scale=3))
    # Mini glowing CRT on grass
    b.append(
        draw_sprite(
            SPRITE_MINI_TUX_CRT,
            {"o": C["void"], "G": "#4c5178", "C": "#122638", "c": C["cyan"], "M": "#2d304f"},
            128,
            188,
            scale=3,
        )
    )
    b.append(
        rect(146, 198, 6, 3, C["mint"])
        .replace("/>", '><animate attributeName="opacity" values="1;1;0;0" dur="1.1s" repeatCount="indefinite"/></rect>')
    )

    # 10. Right ledge props: animated campfire + sitting pixel cat
    fx, fy = 770, 190
    # Soft stepped pixel glow aura
    b.append(rect(fx - 12, fy + 6, 51, 20, C["copper"], ' opacity="0.10"'))
    b.append(rect(fx - 6, fy, 39, 26, C["copper"], ' opacity="0.10"'))
    b.append(rect(fx - 2, fy + 6, 31, 18, C["gold"], ' opacity="0.14"'))
    b.append(
        draw_sprite(
            SPRITE_CAMPFIRE,
            {"Y": C["gold"], "O": C["copper"], "F": "#ff9e64", "R": C["coral"], "B": "#4a3228", "b": "#2b1d17", "o": C["void"]},
            fx,
            fy,
            scale=3,
        )
    )
    # Rising ember particles
    for ei, ex_off in enumerate([8, 14, 18]):
        b.append(
            f'{rect(fx + ex_off, fy, 3, 3, C["gold"] if ei % 2 == 0 else C["copper"])}'
            .replace(
                "/>",
                f'><animate attributeName="y" values="{fy};{fy - 28}" dur="{1.4 + ei * 0.35:.2f}s" begin="{ei * 0.4:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="1;0" dur="{1.4 + ei * 0.35:.2f}s" begin="{ei * 0.4:.1f}s" repeatCount="indefinite"/></rect>',
            )
        )
    b.append(
        draw_sprite(
            SPRITE_CAT_SIT,
            {"o": C["void"], "W": "#2d2842", "C": C["cyan"], "P": C["pink"]},
            816,
            188,
            scale=3,
        )
    )

    # 11. Drifting pixel sakura petals (homage to original profile!)
    for i in range(9):
        px0 = 60 + i * 96
        py0 = -10
        col = C["pink"] if i % 2 == 0 else C["mauve"]
        dur = f"{5.5 + (i % 4) * 1.1:.1f}s"
        begin = f"{i * 0.7:.1f}s"
        b.append(
            f'<g shape-rendering="crispEdges" opacity="0">'
            f'{rect(0, 0, 4, 4, col)}{rect(4, 2, 4, 4, C["rose"])}'
            f'<animateMotion path="M{px0},{py0} L{px0 + 70},245" dur="{dur}" begin="{begin}" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.9;0.9;0" keyTimes="0;0.1;0.85;1" dur="{dur}" begin="{begin}" repeatCount="indefinite"/>'
            f"</g>"
        )

    # 12. Centerpiece RPG Title Banner
    # Top tiny status tag
    tag_text = "PLAYER 01  *  LV." + str(stats["repos_count"])
    tw = text_width(tag_text, scale=2, gap=1) + 46
    tx = (W - tw) // 2
    b.append(rpg_window(tx, 26, tw, 28, bg="#17142b", outer=C["void"], border=C["mauve"], inner=C["border_mid"], rivet=C["pink"], px=2))
    b.append(pixel_text(tx, 34, tag_text, scale=2, color=C["gold"], center_w=tw, gap=1))

    # Giant 3D pixel title: "NISHANT"
    title = stats.get("name", "NISHANT").upper()
    title_grad = [C["text"], C["pink"], C["pink"], C["mauve"], C["mauve"], C["lavender"], C["cyan"]]
    b.append(
        pixel_text(
            0,
            72,
            title,
            scale=10,
            color=title_grad,
            shadow="#1b0e2e",
            shadow_offset=(1, 1),
            gap=1,
            center_w=W,
        )
    )
    # Crisp mid outline sparkle dots flanking title
    b.append(draw_sprite(ICON_DIAMOND, {"1": C["gold"], "2": C["text"]}, 196, 98, scale=3))
    b.append(draw_sprite(ICON_DIAMOND, {"1": C["gold"], "2": C["text"]}, W - 211, 98, scale=3))

    # Subtitle bar
    sub = "LINUX RICER  *  OMARCHY  *  BUILDER"
    b.append(
        pixel_text(
            0,
            158,
            sub,
            scale=2,
            color=C["cyan"],
            shadow="#0a0814",
            shadow_offset=(1, 1),
            gap=1,
            center_w=W,
        )
    )

    # Blinking arcade prompt: "> PRESS START <"
    prompt = "> PRESS START <"
    pw = text_width(prompt, scale=2, gap=1) + 52
    px_box = (W - pw) // 2
    b.append(rpg_window(px_box, 186, pw, 32, bg="#16142c", outer=C["void"], border=C["pink"], inner=C["border_mid"], rivet=C["gold"], px=2))
    b.append(
        f'<g>{pixel_text(px_box, 195, prompt, scale=2, color=C["gold"], center_w=pw, gap=1)}'
        f'<animate attributeName="opacity" values="1;1;0.25;1" keyTimes="0;0.55;0.75;1" dur="1.8s" repeatCount="indefinite"/></g>'
    )

    # Outer crisp 16-bit frame (transparent inner, border overlay)
    fpx = 4
    b.append(rect(0, 0, W, fpx, C["void"]))
    b.append(rect(0, H - fpx, W, fpx, C["void"]))
    b.append(rect(0, 0, fpx, H, C["void"]))
    b.append(rect(W - fpx, 0, fpx, H, C["void"]))
    b.append(rect(fpx, fpx, W - fpx * 2, fpx, C["border_hi"]))
    b.append(rect(fpx, H - fpx * 2, W - fpx * 2, fpx, C["border_mid"]))
    b.append(rect(fpx, fpx, fpx, H - fpx * 2, C["border_hi"]))
    b.append(rect(W - fpx * 2, fpx, fpx, H - fpx * 2, C["border_mid"]))
    # Golden corner pixel gems
    for cx, cy in [(8, 8), (W - 16, 8), (8, H - 16), (W - 16, H - 16)]:
        b.append(rect(cx, cy, 8, 8, C["gold"]))
        b.append(rect(cx + 2, cy + 2, 4, 4, C["text"]))

    return svg_wrap(W, H, "".join(b), f"{title} - Pixel Art GitHub Banner")


def make_divider(label: str, accent: str = C["mauve"]) -> str:
    W, H = 900, 38
    b: list[str] = []
    # Horizontal dashed pixel scanline
    mid_y = H // 2 - 2
    b.append(rect(16, mid_y, W - 32, 4, C["border_mid"], ' opacity="0.7"'))
    b.append(rect(16, mid_y, W - 32, 2, accent, ' opacity="0.55"'))
    for x in range(20, W - 20, 24):
        b.append(rect(x, mid_y - 2, 4, 8, C["void"], ' opacity="0.65"'))

    # Centered plate
    tw = text_width(label, scale=2, gap=1) + 56
    tx = (W - tw) // 2
    b.append(rpg_window(tx, 3, tw, 32, bg=C["bg1"], outer=C["void"], border=accent, inner=C["border_mid"], rivet=C["gold"], px=2))
    # Flanking diamonds
    b.append(draw_sprite(ICON_DIAMOND, {"1": accent, "2": C["text"]}, tx + 10, 14, scale=2))
    b.append(draw_sprite(ICON_DIAMOND, {"1": accent, "2": C["text"]}, tx + tw - 20, 14, scale=2))
    b.append(pixel_text(tx, 12, label, scale=2, color=C["text"], shadow=C["void"], center_w=tw, gap=1))
    return svg_wrap(W, H, "".join(b), label)


def make_player_card(stats: dict) -> str:
    W, H = 900, 268
    b: list[str] = []
    b.append(rpg_window(2, 2, W - 4, H - 4, bg=C["bg1"], border=C["border_hi"], inner=C["border_mid"], rivet=C["gold"], px=2, shadow=False))

    # Left Avatar Portrait Frame
    px, py, pw, ph = 24, 22, 206, 224
    b.append(rpg_window(px, py, pw, ph, bg="#101020", border=C["pink"], inner="#5c3d68", rivet=C["gold"], px=2))
    # Subtle portrait starfield
    rng = random.Random(7)
    for _ in range(18):
        sx = rng.randint(px + 12, px + pw - 16)
        sy = rng.randint(py + 30, py + ph - 48)
        b.append(rect(sx, sy, 2, 2, C["mauve"] if sx % 2 == 0 else C["cyan"], ' opacity="0.6"'))
    # Floor platform
    b.append(rect(px + 18, py + 172, pw - 36, 8, "#2a2b4d"))
    b.append(rect(px + 28, py + 180, pw - 56, 4, "#191a30"))

    # Top tag inside portrait
    b.append(rect(px + 34, py + 12, pw - 68, 22, "#241d42"))
    b.append(pixel_text(px + 34, py + 16, "PLAYER 01", scale=2, color=C["gold"], center_w=pw - 68, gap=1))

    # Animated hooded coder sprite + mini CRT companion
    coder_pal = {
        "o": C["void"],
        "H": "#6c4aa3",
        "h": C["mauve"],
        "O": "#1a1829",
        "E": "#122436",
        "C": C["cyan"],
        "e": C["text"],
        "G": "#2d3257",
        "g": "#495185",
        "m": "#1f233d",
        "M": "#3c4373",
        "P": C["pink"],
        "S": "#e8c4b8",
        "B": "#1f1d30",
    }
    cx, cy = px + 44, py + 48
    b.append(
        f'<g>'
        f'{draw_sprite(SPRITE_CODER, coder_pal, cx, cy, scale=6)}'
        f'<animateTransform attributeName="transform" type="translate" values="0,0;0,-4;0,0" dur="2.8s" repeatCount="indefinite"/>'
        f"</g>"
    )
    # Periodic blink overlay on eyes
    b.append(
        f'<g opacity="0">'
        f'{draw_sprite(SPRITE_CODER_BLINK[6:7], coder_pal, cx, cy + 36, scale=6)}'
        f'<animateTransform attributeName="transform" type="translate" values="0,0;0,-4;0,0" dur="2.8s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.9;0.93;0.96;1" dur="4.2s" repeatCount="indefinite"/>'
        f"</g>"
    )
    # Bottom join chip
    joined = f"EST. {stats['joined_year']}"
    b.append(pixel_text(px, py + 194, joined, scale=2, color=C["cyan"], center_w=pw, gap=1))

    # Right Status Panel
    rx = 252
    rw = W - rx - 24

    # Header row
    b.append(pixel_text(rx, 28, "NAME", scale=2, color=C["muted"]))
    b.append(pixel_text(rx + 66, 26, stats.get("name", "NISHANT").upper(), scale=3, color=C["text"], shadow=C["void"]))

    # Rank badge top right
    badge_x = W - 166
    b.append(rpg_window(badge_x, 22, 142, 36, bg="#251d3d", border=C["gold"], inner="#856330", rivet=C["pink"], px=2))
    rank_label = "S-RANK" if stats["total_stars"] >= 100 else "A-RANK"
    b.append(draw_sprite(ICON_STAR, {"1": C["gold"], "2": C["text"]}, badge_x + 16, 33, scale=2))
    b.append(pixel_text(badge_x + 38, 33, rank_label, scale=2, color=C["gold"], gap=1))

    # Key-value rows
    b.append(pixel_text(rx, 64, "CLASS", scale=2, color=C["muted"]))
    b.append(pixel_text(rx + 78, 64, "STUDENT  /  LINUX RICER", scale=2, color=C["pink"]))

    b.append(pixel_text(rx, 88, "GUILD", scale=2, color=C["muted"]))
    b.append(pixel_text(rx + 78, 88, "OMARCHY + HYPRLAND", scale=2, color=C["cyan"]))

    # Thin divider
    b.append(rect(rx, 112, rw, 2, C["border_mid"], ' opacity="0.65"'))

    # Segmented RPG Bars (HP, MP, XP) mapped to REAL GitHub stats
    def stat_bar(y: int, tag: str, col: str, glow: str, val_text: str, fill_ratio: float, icon: list[str]) -> str:
        out: list[str] = []
        out.append(draw_sprite(icon, {"1": col, "2": C["text"]}, rx, y + 1, scale=2))
        out.append(pixel_text(rx + 22, y + 1, tag, scale=2, color=col))
        bar_x = rx + 82
        bar_w = 344
        bar_h = 18
        # Outer recessed track
        out.append(rect(bar_x - 2, y - 2, bar_w + 4, bar_h + 4, C["void"]))
        out.append(rect(bar_x, y, bar_w, bar_h, "#1a1a2e"))
        segs = 20
        seg_w = (bar_w - 4) // segs
        filled = max(2, min(segs, round(fill_ratio * segs)))
        for s in range(segs):
            sx = bar_x + 2 + s * seg_w
            if s < filled:
                out.append(rect(sx, y + 2, seg_w - 2, bar_h - 4, col))
                out.append(rect(sx, y + 2, seg_w - 2, 4, glow, ' opacity="0.85"'))
            else:
                out.append(rect(sx, y + 2, seg_w - 2, bar_h - 4, "#252642"))
        # Shimmer pulse on last filled segment
        if filled > 0:
            lx = bar_x + 2 + (filled - 1) * seg_w
            out.append(
                rect(lx, y + 2, seg_w - 2, bar_h - 4, C["text"], ' opacity="0.1"')
                .replace("/>", '><animate attributeName="opacity" values="0.05;0.55;0.05" dur="1.8s" repeatCount="indefinite"/></rect>')
            )
        out.append(pixel_text(bar_x + bar_w + 16, y + 1, val_text, scale=2, color=C["text"], gap=1))
        return "".join(out)

    stars_ratio = min(1.0, stats["total_stars"] / 250)
    commits_ratio = min(1.0, stats["total_commits"] / 750)
    contribs_ratio = min(1.0, stats["total_contributions"] / 800)

    b.append(stat_bar(126, "HP", C["coral"], C["pink"], f"{stats['total_stars']} STARS", stars_ratio, ICON_HEART))
    b.append(stat_bar(154, "MP", C["cyan"], C["text"], f"{stats['total_commits']} COMMITS", commits_ratio, ICON_BOLT))
    b.append(stat_bar(182, "XP", C["mint"], C["gold"], f"{stats['total_contributions']} CONTRIB", contribs_ratio, ICON_STAR))

    # Bottom RPG Dialogue Box
    b.append(rpg_window(rx, 212, rw, 36, bg="#111224", border=C["border_mid"], inner=C["void"], rivet=None, px=2))
    quote = '"IF IT IS NOT ROUNDED & DARK, IS IT EVEN A RICE?"'
    b.append(pixel_text(rx + 14, 223, "> " + quote, scale=2, color=C["gold"], gap=1))
    # Blinking down cursor
    b.append(
        f'<g shape-rendering="crispEdges">'
        f'{rect(rx + rw - 22, 226, 10, 4, C["pink"])}{rect(rx + rw - 20, 230, 6, 4, C["pink"])}{rect(rx + rw - 18, 234, 2, 2, C["pink"])}'
        f'<animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></g>'
    )

    return svg_wrap(W, H, "".join(b), "Player Character Sheet")


def make_loadout() -> str:
    W, H = 900, 216
    b: list[str] = []
    b.append(rpg_window(2, 2, W - 4, H - 4, bg=C["bg1"], border=C["border_hi"], inner=C["border_mid"], rivet=C["gold"], px=2))

    rows = [
        ("EQUIPPED", C["cyan"], ["ARCH", "HYPRLAND", "OMARCHY", "NEOVIM", "SHELL", "KITTY"]),
        ("CRAFTING", C["pink"], ["TS", "QML", "KOTLIN", "PYTHON", "RUST", "LUA"]),
    ]

    display_names = {
        "TS": "TS",
        "HYPRLAND": "HYPRLAND",
        "OMARCHY": "OMARCHY",
        "NEOVIM": "NEOVIM",
        "SHELL": "SHELL",
        "KITTY": "KITTY",
        "ARCH": "ARCH",
        "QML": "QML",
        "KOTLIN": "KOTLIN",
        "PYTHON": "PYTHON",
        "RUST": "RUST",
        "LUA": "LUA",
    }
    rarity = {
        "ARCH": C["sky"], "HYPRLAND": C["cyan"], "OMARCHY": C["mauve"],
        "NEOVIM": C["mint"], "SHELL": C["gold"], "KITTY": C["copper"],
        "TS": C["sky"], "QML": C["mint"], "KOTLIN": C["coral"],
        "PYTHON": C["gold"], "RUST": C["copper"], "LUA": C["lavender"],
    }

    slot_w = 122
    slot_h = 80
    gap = 10
    start_x = 96

    for r_idx, (row_lbl, rcol, items) in enumerate(rows):
        ry = 22 + r_idx * 94
        # Side vertical tag
        b.append(rpg_window(18, ry, 68, slot_h, bg="#191830", border=rcol, inner=C["border_mid"], rivet=None, px=2))
        tag_lines = ["DAILY", "GEAR"] if r_idx == 0 else ["MAIN", "STACK"]
        b.append(pixel_text(18, ry + 20, tag_lines[0], scale=2, color=rcol, center_w=68, gap=1))
        b.append(pixel_text(18, ry + 42, tag_lines[1], scale=2, color=C["text"], center_w=68, gap=1))

        for i, key in enumerate(items):
            sx = start_x + i * (slot_w + gap)
            rare = rarity[key]
            b.append(rpg_window(sx, ry, slot_w, slot_h, bg=C["slot"], border=C["border_mid"], inner=C["void"], rivet=None, px=2))
            # Rarity accent strip at top
            b.append(rect(sx + 8, ry + 6, slot_w - 16, 4, rare, ' opacity="0.85"'))
            # Tiny sparkle corner dot
            b.append(rect(sx + slot_w - 14, ry + 14, 4, 4, rare))
            # Icon
            grid, pal = LOADOUT_ICONS[key]
            b.append(draw_sprite(grid, pal, sx + (slot_w - 36) // 2, ry + 16, scale=3))
            # Label (scale 1 or 2 depending on length)
            lbl = display_names[key]
            if text_width(lbl, scale=2, gap=1) <= slot_w - 12:
                b.append(pixel_text(sx, ry + 58, lbl, scale=2, color=C["text"], center_w=slot_w, gap=1))
            else:
                # Compact label for long names
                short_lbl = lbl[:8] if lbl == "TYPESCRIPT" else lbl
                if text_width(short_lbl, scale=2, gap=1) > slot_w - 10:
                    short_lbl = "TS" if lbl == "TYPESCRIPT" else lbl
                b.append(pixel_text(sx, ry + 58, short_lbl, scale=2, color=C["text"], center_w=slot_w, gap=1))

    return svg_wrap(W, H, "".join(b), "Loadout & Tech Inventory")


def make_quest_card(
    filename: str,
    icon_key: str,
    rank: str,
    rank_col: str,
    title: str,
    subtitle: str,
    lang: str,
    lang_col: str,
    stars: int,
    extra_stat: str,
) -> str:
    W, H = 442, 128
    b: list[str] = []
    b.append(rpg_window(2, 2, W - 4, H - 4, bg=C["bg1"], border=rank_col, inner=C["border_mid"], rivet=C["gold"], px=2))

    # Left icon bay
    b.append(rpg_window(16, 18, 86, 86, bg="#121226", border=C["border_mid"], inner=C["void"], rivet=None, px=2))
    grid, pal = QUEST_ICONS[icon_key]
    b.append(draw_sprite(grid, pal, 16 + (86 - 56) // 2, 18 + (86 - 56) // 2, scale=4))

    # Right content
    tx = 118
    # Rank pill
    rw = text_width(rank, scale=2, gap=1) + 18
    b.append(rect(tx, 18, rw, 22, rank_col))
    b.append(pixel_text(tx, 22, rank, scale=2, color=C["void"], center_w=rw, gap=1))

    # Top-right star count
    st_text = f"{stars}"
    sw = text_width(st_text, scale=2, gap=1) + 28
    b.append(rect(W - 18 - sw, 18, sw, 22, "#24223d"))
    b.append(draw_sprite(ICON_STAR, {"1": C["gold"], "2": C["text"]}, W - 18 - sw + 6, 22, scale=2))
    b.append(pixel_text(W - 18 - sw + 24, 22, st_text, scale=2, color=C["gold"], gap=1))

    # Repo title
    b.append(pixel_text(tx, 50, title.upper(), scale=2, color=C["text"], shadow=C["void"], gap=1))

    # Subtitle
    b.append(pixel_text(tx, 74, subtitle.upper(), scale=1, color=C["subtext"], gap=1))
    # Subtle divider
    b.append(rect(tx, 89, W - tx - 18, 2, C["border_mid"], ' opacity="0.55"'))

    # Bottom strip: language gem + extra stat
    b.append(draw_sprite(ICON_DIAMOND, {"1": lang_col, "2": C["text"]}, tx, 98, scale=2))
    b.append(pixel_text(tx + 16, 97, lang.upper(), scale=2, color=lang_col, gap=1))
    b.append(pixel_text(W - 18 - text_width(extra_stat, scale=2, gap=1), 97, extra_stat.upper(), scale=2, color=C["muted"], gap=1))

    return svg_wrap(W, H, "".join(b), f"Quest: {title}")


def make_stats_hud(stats: dict) -> str:
    W, H = 900, 328
    b: list[str] = []
    b.append(rpg_window(2, 2, W - 4, H - 4, bg=C["bg1"], border=C["border_hi"], inner=C["border_mid"], rivet=C["gold"], px=2))

    # Top row: 4 Arcade Stat Score Boxes
    tiles = [
        ("STARS", str(stats["total_stars"]), C["gold"], ICON_STAR),
        ("COMMITS", str(stats["total_commits"]), C["cyan"], ICON_BOLT),
        ("REPOS", str(stats["repos_count"]), C["mauve"], ICON_BOOK),
        ("FOLLOWERS", str(stats["followers"]), C["pink"], ICON_USER),
    ]
    tw = 204
    gap = 12
    for i, (lbl, val, col, icon) in enumerate(tiles):
        tx = 24 + i * (tw + gap)
        b.append(rpg_window(tx, 20, tw, 66, bg="#181930", border=col, inner=C["border_mid"], rivet=None, px=2))
        b.append(draw_sprite(icon, {"1": col, "2": C["text"]}, tx + 18, 39, scale=3))
        b.append(pixel_text(tx + 54, 30, val, scale=3, color=C["text"], shadow=C["void"], gap=1))
        b.append(pixel_text(tx + 54, 58, lbl, scale=2, color=col, gap=1))

    # Middle: Real 1-year Contribution Heatmap Dungeon Grid
    hx, hy, hw, hh = 24, 98, W - 48, 140
    b.append(rpg_window(hx, hy, hw, hh, bg="#101122", border=C["border_mid"], inner=C["void"], rivet=None, px=2))
    b.append(pixel_text(hx + 16, hy + 12, f"CONTRIBUTION DUNGEON  *  {stats['total_contributions']} IN THE LAST YEAR", scale=2, color=C["mint"], gap=1))

    # Legend top right
    ramp = ["#1c1d33", "#42336e", "#7653bf", "#cba6f7", "#f5c2e7", "#fab387"]
    lx = hx + hw - 168
    b.append(pixel_text(lx, hy + 14, "LESS", scale=1, color=C["muted"]))
    for ri, rc in enumerate(ramp):
        b.append(rect(lx + 34 + ri * 14, hy + 13, 10, 10, rc))
    b.append(pixel_text(lx + 122, hy + 14, "MORE", scale=1, color=C["muted"]))

    weeks = stats.get("contrib_weeks", [])
    # Fit up to 53 weeks nicely across grid
    max_weeks = min(53, len(weeks))
    shown_weeks = weeks[-max_weeks:] if max_weeks else []
    cell = 11
    cgap = 3
    grid_w = max_weeks * (cell + cgap) - cgap
    gx0 = hx + (hw - grid_w) // 2
    gy0 = hy + 34

    def level_color(count: int) -> str:
        if count <= 0:
            return ramp[0]
        if count == 1:
            return ramp[1]
        if count <= 3:
            return ramp[2]
        if count <= 6:
            return ramp[3]
        if count <= 10:
            return ramp[4]
        return ramp[5]

    twinkle_idx = 0
    for wi, days in enumerate(shown_weeks):
        for di, cnt in enumerate(days[:7]):
            cx = gx0 + wi * (cell + cgap)
            cy = gy0 + di * (cell + cgap)
            col = level_color(cnt)
            if cnt >= 8:
                twinkle_idx += 1
                dur = f"{1.8 + (twinkle_idx % 5) * 0.4:.1f}s"
                b.append(
                    f'<g>{rect(cx, cy, cell, cell, col)}'
                    f'{rect(cx + 2, cy + 2, 4, 4, C["text"], " opacity=\"0.5\"")}'
                    f'<animate attributeName="opacity" values="0.75;1;0.75" dur="{dur}" repeatCount="indefinite"/></g>'
                )
            else:
                b.append(rect(cx, cy, cell, cell, col))
                if cnt > 0:
                    b.append(rect(cx + 1, cy + 1, cell - 2, 2, C["text"], ' opacity="0.16"'))

    # Bottom: Top Languages Segmented Pixel Bar
    bx, by, bw, bh = 24, 250, W - 48, 56
    b.append(rpg_window(bx, by, bw, bh, bg="#141528", border=C["border_mid"], inner=C["void"], rivet=None, px=2))
    bar_x, bar_y, bar_w, bar_h = bx + 16, by + 12, bw - 32, 14
    b.append(rect(bar_x - 2, bar_y - 2, bar_w + 4, bar_h + 4, C["void"]))

    langs = stats.get("top_langs", [])
    cur_x = bar_x
    for i, lg in enumerate(langs):
        seg_w = int(round(bar_w * lg["pct"] / 100.0))
        if i == len(langs) - 1:
            seg_w = max(4, bar_x + bar_w - cur_x)
        if seg_w <= 0:
            continue
        b.append(rect(cur_x, bar_y, seg_w, bar_h, lg["color"]))
        b.append(rect(cur_x, bar_y, seg_w, 4, C["text"], ' opacity="0.22"'))
        if cur_x > bar_x:
            b.append(rect(cur_x, bar_y, 2, bar_h, C["void"]))
        cur_x += seg_w

    # Language legend line
    lx = bx + 16
    ly = by + 35
    for lg in langs:
        name = lg["name"].upper()
        if name == "TYPESCRIPT":
            name = "TS"
        elif name == "JAVASCRIPT":
            name = "JS"
        label = f"{name} {lg['pct']:.1f}%"
        b.append(rect(lx, ly + 1, 8, 8, lg["color"]))
        b.append(pixel_text(lx + 12, ly + 2, label, scale=1, color=C["subtext"], gap=1))
        lx += 16 + text_width(label, scale=1, gap=1) + 18

    return svg_wrap(W, H, "".join(b), "GitHub Arcade Stats & Contribution Map")


def make_footer(stats: dict) -> str:
    W, H = 900, 136
    rng = random.Random(99)
    b: list[str] = []

    b.append(dither_rect(0, 0, W, H, ["#0d0e1a", "#17142d", "#261b42", "#382252"], cell=6))

    # Stars
    for i in range(28):
        sx = rng.randint(20, W - 24)
        sy = rng.randint(12, 74)
        col = [C["text"], C["pink"], C["cyan"], C["gold"]][i % 4]
        b.append(
            rect(sx, sy, 2 if i % 3 else 4, 2 if i % 3 else 4, col).replace(
                "/>",
                f'><animate attributeName="opacity" values="0.25;1;0.25" dur="{2 + (i % 4) * 0.7:.1f}s" repeatCount="indefinite"/></rect>',
            )
        )

    # Bottom grass ledge
    b.append(rect(0, 96, W, 6, "#2c4c57"))
    b.append(rect(0, 102, W, 6, "#1f3745"))
    b.append(rect(0, 108, W, H - 108, "#121526"))
    for tx in range(18, W - 20, 32):
        b.append(rect(tx, 92, 4, 4, "#3f7075"))

    # Sleeping pixel cat + animated Zzz on left
    b.append(
        draw_sprite(
            SPRITE_CAT_SLEEP,
            {"o": C["void"], "W": "#342e4d", "C": C["cyan"]},
            84,
            76,
            scale=3,
        )
    )
    for zi, zoff in enumerate([0, 12]):
        b.append(
            f'<g>{pixel_text(122 + zoff, 66 - zoff, "Z", scale=2, color=C["lavender"])}'
            f'<animate attributeName="opacity" values="0;1;1;0" dur="2.6s" begin="{zi * 0.9:.1f}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;4,-10" dur="2.6s" begin="{zi * 0.9:.1f}s" repeatCount="indefinite"/></g>'
        )

    # Campfire / lantern on right (stepped soft pixel glow)
    b.append(rect(752, 78, 51, 18, C["copper"], ' opacity="0.10"'))
    b.append(rect(758, 72, 39, 24, C["copper"], ' opacity="0.12"'))
    b.append(rect(762, 78, 31, 16, C["gold"], ' opacity="0.14"'))
    b.append(
        draw_sprite(
            SPRITE_CAMPFIRE,
            {"Y": C["gold"], "O": C["copper"], "F": "#ff9e64", "R": C["coral"], "B": "#4a3228", "b": "#2b1d17", "o": C["void"]},
            764,
            72,
            scale=3,
        )
    )

    # Center text
    b.append(draw_sprite(ICON_HEART, {"1": C["coral"], "2": C["pink"]}, 226, 28, scale=2))
    b.append(draw_sprite(ICON_HEART, {"1": C["coral"], "2": C["pink"]}, W - 240, 28, scale=2))
    b.append(
        pixel_text(0, 28, "GAME SAVED  *  THANKS FOR VISITING", scale=2, color=C["pink"], shadow=C["void"], center_w=W, gap=1)
    )
    b.append(
        pixel_text(0, 56, f"PLAYER 1 : {stats['login'].upper()}", scale=2, color=C["cyan"], shadow=C["void"], center_w=W, gap=1)
    )
    b.append(
        pixel_text(0, 114, "INSERT COIN TO CONTINUE", scale=1, color=C["gold"], center_w=W, gap=1)
    )

    # Crisp outer frame
    b.append(rect(0, 0, W, 4, C["void"]))
    b.append(rect(0, H - 4, W, 4, C["void"]))
    b.append(rect(0, 0, 4, H, C["void"]))
    b.append(rect(W - 4, 0, 4, H, C["void"]))
    b.append(rect(4, 4, W - 8, 4, C["border_mid"]))
    b.append(rect(4, H - 8, W - 8, 4, C["border_hi"]))
    b.append(rect(4, 4, 4, H - 8, C["border_mid"]))
    b.append(rect(W - 8, 4, 4, H - 8, C["border_mid"]))

    return svg_wrap(W, H, "".join(b), "Pixel Art Footer - Game Saved")


def main() -> int:
    stats = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    ASSETS.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, str] = {
        "hero-banner.svg": make_hero(stats),
        "divider-sheet.svg": make_divider("CHARACTER SHEET", C["pink"]),
        "divider-loadout.svg": make_divider("LOADOUT & TECH", C["cyan"]),
        "divider-quests.svg": make_divider("FEATURED QUESTS", C["gold"]),
        "divider-stats.svg": make_divider("ARCADE STATS", C["mint"]),
        "divider-sidequests.svg": make_divider("SIDE QUESTS", C["mauve"]),
        "player-card.svg": make_player_card(stats),
        "loadout.svg": make_loadout(),
        "stats-hud.svg": make_stats_hud(stats),
        "footer.svg": make_footer(stats),
    }

    # Build featured quest cards from live stats
    feat_map = {r["name"]: r for r in stats.get("featured", [])}
    card_specs = [
        ("quest-coppernight.svg", "coppernight", "omarchy-coppernight-theme", "S-RANK", C["copper"], "COPPER NIGHT THEME", "OLED COPPER & MAUVE OMARCHY RICE", "SHELL", C["mint"]),
        ("quest-macchiato.svg", "macchiato", "omarchy-macchiato-core-theme", "A-RANK", C["mauve"], "MACCHIATO CORE", "SOLID-STATE CATPPUCCIN MACCHIATO", "LUA", C["sky"]),
        ("quest-lavender.svg", "lavender", "omarchy-lavender-theme", "A-RANK", C["pink"], "LAVENDER THEME", "UNIFIED PURPLE DARK OMARCHY RICE", "LESS", C["lavender"]),
        ("quest-ronin.svg", "ronin", "omarchy-midnight-ronin", "B-RANK", C["coral"], "MIDNIGHT RONIN", "DARK LATE-NIGHT SAMURAI RICE", "CSS", C["pink"]),
        ("quest-metaclean.svg", "metaclean", "MetaClean", "QUEST", C["mint"], "METACLEAN", "OFFLINE ANDROID METADATA STRIPPER", "KOTLIN", C["mauve"]),
        ("quest-eyecare.svg", "eyecare", "omarchy-eyecare", "QUEST", C["cyan"], "OMARCHY EYECARE", "20-20-20 HYPRLAND BREAK MANAGER", "PYTHON", C["gold"]),
    ]

    for fname, ikey, rname, rank, rcol, title, sub, lang, lcol in card_specs:
        r = feat_map.get(rname, {"stars": 0, "forks": 0})
        forks = r.get("forks", 0)
        extra = f"{forks} FORK" if forks == 1 else (f"{forks} FORKS" if forks > 1 else "OPEN SOURCE")
        outputs[fname] = make_quest_card(fname, ikey, rank, rcol, title, sub, lang, lcol, r.get("stars", 0), extra)

    for name, svg in outputs.items():
        path = ASSETS / name
        path.write_text(svg, encoding="utf-8")
        print(f"Generated {path.relative_to(ROOT)} ({len(svg):,} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
