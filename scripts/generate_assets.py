#!/usr/bin/env python3
"""Generate animated, self-contained Anime-style SVGs for Nishant's GitHub profile.

Pure vector SVG + native SMIL animations (<animate>, <animateTransform>, <animateMotion>)
so GitHub's README image proxy renders crisp, retina-sharp animated artwork with zero
external dependencies or third-party badge services.
"""
from __future__ import annotations

import html
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "profile_stats.json"
ASSETS = ROOT / "assets"

# ---------------------------------------------------------------------------
# Palette: Midnight Sakura × Neo-Kyoto Twilight
# ---------------------------------------------------------------------------
C = {
    "void": "#070812",
    "bg0": "#0b0c18",
    "bg1": "#111226",
    "bg2": "#181934",
    "glass": "#13142c",
    "slot": "#1b1c38",
    "slot_hi": "#282a4f",
    "border": "#36305c",
    "border_hi": "#8f71d8",
    "mauve": "#cba6f7",
    "lavender": "#b4befe",
    "violet": "#7c52cc",
    "pink": "#f5c2e7",
    "sakura": "#ff9ec7",
    "rose": "#f2cdcd",
    "coral": "#f38ba8",
    "crimson": "#d94f78",
    "copper": "#fab387",
    "gold": "#f9e2af",
    "mint": "#a6e3a1",
    "teal": "#94e2d5",
    "cyan": "#89dceb",
    "sky": "#89b4fa",
    "text": "#f4f5ff",
    "subtext": "#c2c6e3",
    "muted": "#8b90b8",
    "dim": "#585d82",
}

FONT_SANS = "ui-sans-serif, 'Segoe UI', 'Noto Sans', 'Helvetica Neue', Arial, sans-serif"
FONT_JP = "'Noto Sans CJK JP', 'Hiragino Kaku Gothic ProN', 'Yu Gothic', 'Meiryo', sans-serif"
FONT_MONO = "'JetBrainsMono Nerd Font', 'Fira Code', ui-monospace, 'SFMono-Regular', Menlo, monospace"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def svg_doc(w: int, h: int, defs: str, body: str, title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">\n'
        f"<title>{esc(title)}</title>\n"
        f"<defs>\n{defs}\n</defs>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def petal_path(scale: float = 1.0) -> str:
    """Delicate notched Japanese sakura blossom petal path centered around (0,0)."""
    s = scale
    return (
        f"M0,{0*s:.1f} "
        f"C{4*s:.1f},{-9*s:.1f} {13*s:.1f},{-9*s:.1f} {17*s:.1f},{-2*s:.1f} "
        f"L{13.5*s:.1f},{0*s:.1f} "
        f"L{17*s:.1f},{2*s:.1f} "
        f"C{13*s:.1f},{9*s:.1f} {4*s:.1f},{9*s:.1f} 0,{0*s:.1f} Z"
    )


def sparkle_path(r_out: float = 8.0, r_in: float = 1.8) -> str:
    """Crisp 4-point anime star sparkle centered at (0,0)."""
    return (
        f"M0,{-r_out:.1f} "
        f"L{r_in:.1f},{-r_in:.1f} L{r_out:.1f},0 "
        f"L{r_in:.1f},{r_in:.1f} L0,{r_out:.1f} "
        f"L{-r_in:.1f},{r_in:.1f} L{-r_out:.1f},0 "
        f"L{-r_in:.1f},{-r_in:.1f} Z"
    )


def sakura_flower(cx: float, cy: float, r: float, color: str = C["pink"], center: str = C["gold"], opacity: float = 0.95) -> str:
    """Five-petal stylized sakura blossom."""
    petals = []
    for i in range(5):
        ang = i * 72 - 90
        petals.append(
            f'<path d="M0,0 C{-r*0.42:.1f},{-r*0.5:.1f} {-r*0.36:.1f},{-r*1.08:.1f} {-r*0.09:.1f},{-r:.1f} '
            f'L0,{-r*0.8:.1f} L{r*0.09:.1f},{-r:.1f} '
            f'C{r*0.36:.1f},{-r*1.08:.1f} {r*0.42:.1f},{-r*0.5:.1f} 0,0 Z" '
            f'fill="{color}" transform="rotate({ang})"/>'
        )
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f})" opacity="{opacity}">'
        f'{"".join(petals)}'
        f'<circle cx="0" cy="0" r="{r*0.24:.1f}" fill="{center}"/>'
        f"</g>"
    )


def drifting_petals(
    count: int,
    w: int,
    h: int,
    seed: int = 1,
    colors: tuple[str, ...] = (C["pink"], C["sakura"], C["mauve"], C["rose"], "#ffe6f2"),
    min_scale: float = 0.45,
    max_scale: float = 1.0,
    min_dur: float = 6.5,
    max_dur: float = 12.0,
    opacity: float = 0.88,
) -> str:
    """Generate smooth curved-path falling, spinning sakura petals."""
    # Floating/drifting petals — visible immediately on frame 0 & smoothly animated in browsers
    rng = random.Random(seed)
    out: list[str] = []
    for i in range(count):
        x0 = rng.uniform(-20, w - 30)
        y0 = rng.uniform(-26, -8)
        dx1 = rng.uniform(35, 110)
        dx2 = rng.uniform(-25, 75)
        x3 = x0 + dx1 + dx2 + rng.uniform(25, 85)
        y3 = h + 26
        path = (
            f"M{x0:.1f},{y0:.1f} "
            f"C{x0 + dx1:.1f},{h * 0.30:.1f} "
            f"{x0 + dx1 + dx2:.1f},{h * 0.68:.1f} "
            f"{x3:.1f},{y3:.1f}"
        )
        sc = rng.uniform(min_scale, max_scale)
        dur = rng.uniform(min_dur, max_dur)
        begin = -rng.uniform(0, dur)
        rot_dur = rng.uniform(3.2, 6.2)
        rot_dir = 360 if i % 2 == 0 else -360
        col = colors[i % len(colors)]
        p = petal_path(sc)
        out.append(
            f'<g opacity="{opacity * 0.85:.2f}">'
            f'<animateMotion path="{path}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;{opacity:.2f};{opacity:.2f};0" '
            f'keyTimes="0;0.1;0.82;1" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<path d="{p}" fill="{col}">'
            f'<animateTransform attributeName="transform" type="rotate" '
            f'from="0" to="{rot_dir}" dur="{rot_dur:.2f}s" repeatCount="indefinite"/>'
            f"</path>"
            f"</g>"
        )
    return "".join(out)


def fireflies(count: int, x_min: int, x_max: int, y_min: int, y_max: int, seed: int = 7) -> str:
    """Gentle glowing spirit orbs / fireflies floating upward."""
    rng = random.Random(seed)
    colors = (C["gold"], C["copper"], C["pink"], C["cyan"])
    out: list[str] = []
    for i in range(count):
        cx = rng.uniform(x_min, x_max)
        cy = rng.uniform(y_min, y_max)
        r = rng.uniform(1.6, 3.0)
        col = colors[i % len(colors)]
        dur = rng.uniform(3.5, 6.5)
        begin = -rng.uniform(0, dur)
        dy = rng.uniform(22, 46)
        dx = rng.uniform(-16, 16)
        out.append(
            f'<g opacity="0">'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 2.8:.1f}" fill="{col}" opacity="0.22"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{col}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.45:.1f}" fill="#ffffff"/>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0,0;{dx:.1f},{-dy * 0.5:.1f};{-dx * 0.4:.1f},{-dy:.1f}" '
            f'dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.95;0.6;1;0" '
            f'dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f"</g>"
        )
    return "".join(out)


def twinkling_stars(count: int, x_min: int, x_max: int, y_min: int, y_max: int, seed: int = 11, avoid: tuple[int, int, int, int] | None = None) -> str:
    """Mix of tiny soft stars and 4-point anime sparkles."""
    rng = random.Random(seed)
    colors = ("#ffffff", C["pink"], C["cyan"], C["gold"], C["lavender"])
    out: list[str] = []
    for i in range(count):
        sx = rng.uniform(x_min, x_max)
        sy = rng.uniform(y_min, y_max)
        if avoid and avoid[0] < sx < avoid[2] and avoid[1] < sy < avoid[3]:
            continue
        col = colors[i % len(colors)]
        dur = rng.uniform(2.0, 4.8)
        begin = -rng.uniform(0, dur)
        if i % 5 == 0:
            r_out = rng.uniform(5.0, 9.0)
            out.append(
                f'<path d="{sparkle_path(r_out, r_out * 0.22)}" transform="translate({sx:.1f},{sy:.1f})" fill="{col}">'
                f'<animate attributeName="opacity" values="0.2;1;0.35;0.95;0.2" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
                f"</path>"
            )
        else:
            r = rng.uniform(1.0, 2.2)
            out.append(
                f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r:.1f}" fill="{col}">'
                f'<animate attributeName="opacity" values="0.18;0.95;0.18" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
                f"</circle>"
            )
    return "".join(out)


def shooting_star(path: str, dur: float, begin: float, color: str = C["cyan"]) -> str:
    """Animated anime shooting star / comet streak."""
    return (
        f'<g opacity="0">'
        f'<animateMotion path="{path}" dur="{dur:.1f}s" begin="{begin:.1f}s" rotate="auto" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;0;1;0.95;0;0" '
        f'keyTimes="0;0.06;0.10;0.24;0.30;1" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<line x1="-90" y1="0" x2="0" y2="0" stroke="{color}" stroke-width="2.4" stroke-linecap="round" opacity="0.55"/>'
        f'<line x1="-42" y1="0" x2="0" y2="0" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round" opacity="0.9"/>'
        f'<circle cx="0" cy="0" r="3.2" fill="#ffffff"/>'
        f'<circle cx="0" cy="0" r="6.5" fill="{color}" opacity="0.35"/>'
        f"</g>"
    )


def cloud_cluster(x: float, y: float, w: float, body_col: str, rim_col: str, scale: float = 1.0) -> str:
    """Soft painterly anime cumulus cloud bank."""
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) scale({scale:.2f})">'
        f'<path d="M0,32 Q12,18 32,20 Q44,0 70,6 Q92,-10 120,8 Q144,2 162,18 Q186,16 198,32 Z" fill="{rim_col}" opacity="0.72"/>'
        f'<path d="M4,34 Q16,22 36,24 Q48,5 72,11 Q94,-4 120,12 Q144,7 160,22 Q182,20 194,34 Z" fill="{body_col}"/>'
        f"</g>"
    )


def glowing_lantern(x: float, y: float, scale: float = 1.0, sway_dur: float = 5.0, begin: float = 0.0) -> str:
    """Traditional hanging Japanese chōchin paper lantern with breathing glow."""
    return (
        f'<g transform="translate({x:.1f},{y:.1f})">'
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" values="-4 0 0;4 0 0;-4 0 0" '
        f'dur="{sway_dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<line x1="0" y1="0" x2="0" y2="{10*scale:.1f}" stroke="#231a2f" stroke-width="1.5"/>'
        f'<circle cx="0" cy="{22*scale:.1f}" r="{28*scale:.1f}" fill="{C["copper"]}" opacity="0.14">'
        f'<animate attributeName="opacity" values="0.11;0.24;0.11" dur="3.4s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f"</circle>"
        f'<circle cx="0" cy="{22*scale:.1f}" r="{16*scale:.1f}" fill="{C["gold"]}" opacity="0.22">'
        f'<animate attributeName="opacity" values="0.18;0.34;0.18" dur="3.4s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f"</circle>"
        f'<rect x="{-5.5*scale:.1f}" y="{9*scale:.1f}" width="{11*scale:.1f}" height="{3*scale:.1f}" rx="1.2" fill="#2b1724"/>'
        f'<ellipse cx="0" cy="{22*scale:.1f}" rx="{8.5*scale:.1f}" ry="{11.5*scale:.1f}" fill="url(#lanternGlow)"/>'
        f'<ellipse cx="0" cy="{22*scale:.1f}" rx="{8.5*scale:.1f}" ry="{11.5*scale:.1f}" fill="none" stroke="#a64b42" stroke-width="0.9" opacity="0.6"/>'
        f'<line x1="{-7.8*scale:.1f}" y1="{17*scale:.1f}" x2="{7.8*scale:.1f}" y2="{17*scale:.1f}" stroke="#b85a4a" stroke-width="0.7" opacity="0.5"/>'
        f'<line x1="{-8.4*scale:.1f}" y1="{22*scale:.1f}" x2="{8.4*scale:.1f}" y2="{22*scale:.1f}" stroke="#b85a4a" stroke-width="0.7" opacity="0.5"/>'
        f'<line x1="{-7.8*scale:.1f}" y1="{27*scale:.1f}" x2="{7.8*scale:.1f}" y2="{27*scale:.1f}" stroke="#b85a4a" stroke-width="0.7" opacity="0.5"/>'
        f'<rect x="{-5*scale:.1f}" y="{32.5*scale:.1f}" width="{10*scale:.1f}" height="{3*scale:.1f}" rx="1.2" fill="#2b1724"/>'
        f'<line x1="0" y1="{35.5*scale:.1f}" x2="0" y2="{42*scale:.1f}" stroke="{C["coral"]}" stroke-width="1.3"/>'
        f"</g></g>"
    )


# ---------------------------------------------------------------------------
# Crisp Vector Icons (Tech Loadout + Quest Badges + Stats)
# ---------------------------------------------------------------------------
def vector_loadout_icon(key: str, cx: float, cy: float) -> str:
    """Clean, scalable vector tech/tool emblems centered at (cx, cy), ~32×32 box."""
    t = f'transform="translate({cx:.1f},{cy:.1f})"'
    icons = {
        "ARCH": (
            f'<g {t}>'
            f'<path d="M0,-14 L4,-5 L11,11 Q4,7 0,7 Q-4,7 -11,11 L-4,-5 Z" fill="none" stroke="{C["cyan"]}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M0,-14 C2,-7 6,2 10,10 C6,7 2,5 0,2 C-2,5 -6,7 -10,10 C-6,2 -2,-7 0,-14 Z" fill="{C["sky"]}" opacity="0.88"/>'
            f'<path d="M0,1 C2,4 3,6 3,9 L-3,9 C-3,6 -2,4 0,1 Z" fill="{C["bg2"]}"/>'
            f"</g>"
        ),
        "HYPRLAND": (
            f'<g {t}>'
            f'<rect x="-13" y="-12" width="12" height="24" rx="2.5" fill="{C["cyan"]}" opacity="0.9"/>'
            f'<rect x="1.5" y="-12" width="11.5" height="11" rx="2.5" fill="{C["pink"]}" opacity="0.9"/>'
            f'<rect x="1.5" y="1.5" width="11.5" height="10.5" rx="2.5" fill="{C["mauve"]}" opacity="0.9"/>'
            f'<circle cx="-7" cy="-6" r="1.4" fill="{C["void"]}"/>'
            f"</g>"
        ),
        "OMARCHY": (
            f'<g {t}>'
            f'<circle cx="0" cy="0" r="12.5" fill="none" stroke="{C["mauve"]}" stroke-width="2.6"/>'
            f'<circle cx="0" cy="0" r="7.5" fill="none" stroke="{C["pink"]}" stroke-width="1.8" stroke-dasharray="6 4"/>'
            f'<path d="M0,-4.5 L3.8,0 L0,4.5 L-3.8,0 Z" fill="{C["gold"]}"/>'
            f"</g>"
        ),
        "NEOVIM": (
            f'<g {t}>'
            f'<path d="M-11,-11 L-5,-13 L-5,13 L-11,10 Z" fill="{C["mint"]}"/>'
            f'<path d="M5,-13 L11,-10 L11,11 L5,13 Z" fill="{C["sky"]}"/>'
            f'<path d="M-5,-13 L5,5 L5,13 L-5,-5 Z" fill="{C["teal"]}"/>'
            f"</g>"
        ),
        "SHELL": (
            f'<g {t}>'
            f'<rect x="-13.5" y="-11.5" width="27" height="23" rx="4" fill="#101222" stroke="{C["gold"]}" stroke-width="1.8"/>'
            f'<path d="M-8,-4 L-3,0 L-8,4" fill="none" stroke="{C["mint"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<line x1="0" y1="4.5" x2="7.5" y2="4.5" stroke="{C["gold"]}" stroke-width="2.4" stroke-linecap="round"/>'
            f"</g>"
        ),
        "KITTY": (
            f'<g {t}>'
            f'<path d="M-10,-4 L-11,-13 L-3,-8 Q0,-9 3,-8 L11,-13 L10,-4 C12,3 9,11 0,12 C-9,11 -12,3 -10,-4 Z" fill="{C["copper"]}" opacity="0.92"/>'
            f'<path d="M-8,-5 L-8.5,-10 L-4.5,-7 Z" fill="{C["pink"]}"/>'
            f'<path d="M8,-5 L8.5,-10 L4.5,-7 Z" fill="{C["pink"]}"/>'
            f'<ellipse cx="-4.2" cy="1" rx="1.8" ry="2.2" fill="{C["void"]}"/>'
            f'<ellipse cx="4.2" cy="1" rx="1.8" ry="2.2" fill="{C["void"]}"/>'
            f'<circle cx="-3.6" cy="0.3" r="0.7" fill="#fff"/>'
            f'<circle cx="4.8" cy="0.3" r="0.7" fill="#fff"/>'
            f'<path d="M-2,4.5 L0,6 L2,4.5" fill="none" stroke="{C["void"]}" stroke-width="1.3" stroke-linecap="round"/>'
            f"</g>"
        ),
        "TS": (
            f'<g {t}>'
            f'<rect x="-13" y="-13" width="26" height="26" rx="5" fill="#3178c6"/>'
            f'<text x="0" y="6.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="14" font-weight="800" fill="#ffffff">TS</text>'
            f"</g>"
        ),
        "QML": (
            f'<g {t}>'
            f'<polygon points="0,-13 11.5,-6.5 11.5,6.5 0,13 -11.5,6.5 -11.5,-6.5" fill="#183828" stroke="{C["mint"]}" stroke-width="2"/>'
            f'<text x="0" y="4.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="9" font-weight="800" fill="{C["mint"]}">QML</text>'
            f"</g>"
        ),
        "KOTLIN": (
            f'<g {t}>'
            f'<path d="M-12,-12 L12,-12 L0,0 L12,12 L-12,12 Z" fill="url(#kotlinGrad)"/>'
            f"</g>"
        ),
        "PYTHON": (
            f'<g {t}>'
            f'<path d="M-1,-12 C-7,-12 -8,-9 -8,-5 L0,-5 L0,-3 L-11,-3 C-13,-3 -13,5 -8,6 L-5,6 L-5,1 C-5,-1 -3,-2 -1,-2 L5,-2 C7,-2 8,-4 8,-6 C8,-10 5,-12 -1,-12 Z" fill="{C["sky"]}"/>'
            f'<path d="M1,12 C7,12 8,9 8,5 L0,5 L0,3 L11,3 C13,3 13,-5 8,-6 L5,-6 L5,-1 C5,1 3,2 1,2 L-5,2 C-7,2 -8,4 -8,6 C-8,10 -5,12 1,12 Z" fill="{C["gold"]}"/>'
            f'<circle cx="-3.5" cy="-8.5" r="1.3" fill="{C["void"]}"/>'
            f'<circle cx="3.5" cy="8.5" r="1.3" fill="{C["void"]}"/>'
            f"</g>"
        ),
        "RUST": (
            f'<g {t}>'
            f'<circle cx="0" cy="0" r="9.5" fill="none" stroke="{C["copper"]}" stroke-width="3.2"/>'
            f'<circle cx="0" cy="0" r="12" fill="none" stroke="{C["gold"]}" stroke-width="2.4" stroke-dasharray="3.2 4.3"/>'
            f'<text x="0" y="4.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="900" fill="{C["text"]}">R</text>'
            f"</g>"
        ),
        "LUA": (
            f'<g {t}>'
            f'<circle cx="0" cy="1" r="10.5" fill="#2c53c9"/>'
            f'<circle cx="3.8" cy="-2.8" r="3.4" fill="#ffffff"/>'
            f'<circle cx="10.5" cy="-9.5" r="2.6" fill="{C["sky"]}"/>'
            f'<circle cx="0" cy="1" r="12.5" fill="none" stroke="{C["lavender"]}" stroke-width="1" stroke-dasharray="2.5 3.2" opacity="0.8"/>'
            f"</g>"
        ),
    }
    return icons[key]


def quest_icon(key: str, cx: float, cy: float) -> str:
    """Clean glowing anime emblem icons for the 6 featured quest cards."""
    t = f'transform="translate({cx:.1f},{cy:.1f})"'
    icons = {
        "coppernight": (
            f'<g {t}>'
            f'<path d="M5,-14 A14,14 0 1,0 14,7 A11,11 0 1,1 5,-14 Z" fill="{C["copper"]}"/>'
            f'<path d="{sparkle_path(5.5, 1.3)}" transform="translate(8,-7)" fill="{C["gold"]}"/>'
            f'<circle cx="2" cy="2" r="1.4" fill="{C["pink"]}"/>'
            f"</g>"
        ),
        "macchiato": (
            f'<g {t}>'
            f'<path d="M-11,-3 L7,-3 L7,8 A7,7 0 0,1 0,15 L-4,15 A7,7 0 0,1 -11,8 Z" fill="{C["lavender"]}"/>'
            f'<path d="M7,0 L11,0 A4,4 0 0,1 11,8 L7,8" fill="none" stroke="{C["mauve"]}" stroke-width="2.4"/>'
            f'<line x1="-13" y1="17" x2="10" y2="17" stroke="{C["pink"]}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M-6,-8 Q-8,-12 -5,-15" fill="none" stroke="{C["pink"]}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path d="M0,-8 Q-2,-12 1,-15" fill="none" stroke="{C["mauve"]}" stroke-width="1.8" stroke-linecap="round"/>'
            f"</g>"
        ),
        "lavender": (
            f'<g {t}>'
            f'{sakura_flower(0, -1, 13.5, C["pink"], C["gold"], 0.96)}'
            f'<circle cx="0" cy="-1" r="2.2" fill="#fff"/>'
            f"</g>"
        ),
        "ronin": (
            f'<g {t}>'
            f'<line x1="-12" y1="12" x2="13" y2="-13" stroke="{C["cyan"]}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<line x1="-11" y1="11" x2="12" y2="-12" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round"/>'
            f'<line x1="-8" y1="2" x2="-2" y2="8" stroke="{C["gold"]}" stroke-width="3" stroke-linecap="round"/>'
            f'<line x1="-14" y1="14" x2="-6" y2="6" stroke="{C["crimson"]}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="{sparkle_path(4.5, 1.0)}" transform="translate(10,-10)" fill="{C["pink"]}"/>'
            f"</g>"
        ),
        "metaclean": (
            f'<g {t}>'
            f'<path d="M0,-15 L12,-10 L12,0 C12,8.5 6.5,13 0,16 C-6.5,13 -12,8.5 -12,0 L-12,-10 Z" fill="#173832" stroke="{C["mint"]}" stroke-width="2.2"/>'
            f'<path d="M-5,0 L-1.5,4 L6,-4" fill="none" stroke="{C["gold"]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
            f"</g>"
        ),
        "eyecare": (
            f'<g {t}>'
            f'<path d="M-15,0 Q-7,-12 0,-12 Q7,-12 15,0 Q7,12 0,12 Q-7,12 -15,0 Z" fill="#152b40" stroke="{C["cyan"]}" stroke-width="2.2"/>'
            f'<circle cx="0" cy="0" r="6" fill="{C["sky"]}"/>'
            f'<circle cx="0" cy="0" r="3" fill="{C["void"]}"/>'
            f'<circle cx="2.2" cy="-2.2" r="1.6" fill="#ffffff"/>'
            f'<circle cx="-1.8" cy="2" r="1" fill="{C["pink"]}"/>'
            f"</g>"
        ),
    }
    return icons[key]


def mini_icon(kind: str, cx: float, cy: float, color: str, scale: float = 1.0) -> str:
    t = f'transform="translate({cx:.1f},{cy:.1f}) scale({scale:.2f})"'
    if kind == "star":
        return f'<path {t} d="M0,-8 L2.4,-2.6 L8,-2 L3.8,2 L5,7.8 L0,4.8 L-5,7.8 L-3.8,2 L-8,-2 L-2.4,-2.6 Z" fill="{color}"/>'
    if kind == "heart":
        return f'<path {t} d="M0,7 C-1.5,5.5 -8,1 -8,-3.5 C-8,-6.8 -5.5,-8.5 -3,-8.5 C-1.2,-8.5 0,-7.3 0,-6 C0,-7.3 1.2,-8.5 3,-8.5 C5.5,-8.5 8,-6.8 8,-3.5 C8,1 1.5,5.5 0,7 Z" fill="{color}"/>'
    if kind == "bolt":
        return f'<path {t} d="M1,-9 L-6,1 L0,1 L-1.5,9 L6,-1 L0,-1 Z" fill="{color}"/>'
    if kind == "repo":
        return (
            f'<g {t}>'
            f'<rect x="-6.5" y="-8" width="13" height="16" rx="2" fill="none" stroke="{color}" stroke-width="1.8"/>'
            f'<line x1="-3.5" y1="-3" x2="3.5" y2="-3" stroke="{color}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<line x1="-3.5" y1="1" x2="2" y2="1" stroke="{color}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<circle cx="-3" cy="5" r="1.2" fill="{color}"/>'
            f"</g>"
        )
    if kind == "users":
        return (
            f'<g {t}>'
            f'<circle cx="0" cy="-3.5" r="3.8" fill="{color}"/>'
            f'<path d="M-7,7.5 C-7,3 -3.5,1 0,1 C3.5,1 7,3 7,7.5 Z" fill="{color}"/>'
            f"</g>"
        )
    return f'<circle cx="{cx}" cy="{cy}" r="{4*scale}" fill="{color}"/>'


# ---------------------------------------------------------------------------
# 1. Hero Banner — Panoramic Anime Twilight Shrine Scene
# ---------------------------------------------------------------------------
def make_hero(stats: dict) -> str:
    W, H = 960, 360
    name = stats.get("name", "Nishant").upper()
    lv = stats.get("repos_count", 17)

    defs = f"""
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#070814"/>
    <stop offset="28%" stop-color="#14112e"/>
    <stop offset="56%" stop-color="#2c194a"/>
    <stop offset="78%" stop-color="#6b3261"/>
    <stop offset="93%" stop-color="#c9717c"/>
    <stop offset="100%" stop-color="#fab387"/>
  </linearGradient>
  <radialGradient id="moonHalo" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#fff4d6" stop-opacity="0.55"/>
    <stop offset="35%" stop-color="#f5c2e7" stop-opacity="0.22"/>
    <stop offset="100%" stop-color="#cba6f7" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="duskGlow" cx="50%" cy="100%" r="60%">
    <stop offset="0%" stop-color="#fab387" stop-opacity="0.45"/>
    <stop offset="45%" stop-color="#f5c2e7" stop-opacity="0.16"/>
    <stop offset="100%" stop-color="#0e0f1c" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="lanternGlow" cx="50%" cy="48%" r="52%">
    <stop offset="0%" stop-color="#fff6d1"/>
    <stop offset="55%" stop-color="#fab387"/>
    <stop offset="100%" stop-color="#e36d70"/>
  </radialGradient>
  <radialGradient id="stoneGlow" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#ffe7b3" stop-opacity="0.85"/>
    <stop offset="40%" stop-color="#fab387" stop-opacity="0.28"/>
    <stop offset="100%" stop-color="#fab387" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="centerScrim" cx="50%" cy="48%" r="48%">
    <stop offset="0%" stop-color="#0b0b1a" stop-opacity="0.62"/>
    <stop offset="65%" stop-color="#0b0b1a" stop-opacity="0.28"/>
    <stop offset="100%" stop-color="#0b0b1a" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="titleGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#ffffff"/>
    <stop offset="45%" stop-color="#ffd9ef"/>
    <stop offset="78%" stop-color="#cba6f7"/>
    <stop offset="100%" stop-color="#89dceb"/>
  </linearGradient>
  <linearGradient id="frameGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#f5c2e7" stop-opacity="0.9"/>
    <stop offset="50%" stop-color="#cba6f7" stop-opacity="0.65"/>
    <stop offset="100%" stop-color="#89dceb" stop-opacity="0.85"/>
  </linearGradient>
  <linearGradient id="toriiGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#f06e8c"/>
    <stop offset="100%" stop-color="#8a2c4f"/>
  </linearGradient>
  <linearGradient id="shimmerBar" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
    <stop offset="50%" stop-color="#ffffff" stop-opacity="0.28"/>
    <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="pillBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#191636" stop-opacity="0.82"/>
    <stop offset="100%" stop-color="#121126" stop-opacity="0.88"/>
  </linearGradient>
  <filter id="softGlow" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="5" result="blur"/>
    <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="heroClip">
    <rect x="0" y="0" width="{W}" height="{H}" rx="22"/>
  </clipPath>
  <clipPath id="badgeClip">
    <rect x="330" y="42" width="300" height="32" rx="16"/>
  </clipPath>
"""

    b: list[str] = ['<g clip-path="url(#heroClip)">']
    # Sky & horizon glow
    b.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    b.append(f'<rect width="{W}" height="{H}" fill="url(#duskGlow)"/>')

    # Faint dreamy nebula arcs
    b.append(
        f'<ellipse cx="260" cy="95" rx="220" ry="70" fill="{C["mauve"]}" opacity="0.10" transform="rotate(-12 260 95)"/>'
        f'<ellipse cx="700" cy="110" rx="200" ry="65" fill="{C["pink"]}" opacity="0.09" transform="rotate(9 700 110)"/>'
    )

    # Stars & sparkles
    b.append(twinkling_stars(46, 18, W - 18, 14, 210, seed=42, avoid=(280, 75, 680, 235)))

    # Shooting stars
    b.append(shooting_star("M90,34 L420,165", dur=8.2, begin=0.8, color=C["cyan"]))
    b.append(shooting_star("M640,22 L910,148", dur=10.5, begin=4.1, color=C["pink"]))

    # Crescent moon + halo
    mx, my = 805, 86
    b.append(f'<circle cx="{mx}" cy="{my}" r="88" fill="url(#moonHalo)"/>')
    b.append(
        f'<g transform="translate({mx},{my})">'
        f'<path d="M8,-34 A36,36 0 1,0 32,20 A29,29 0 1,1 8,-34 Z" fill="#fff6db"/>'
        f'<path d="M8,-34 A36,36 0 1,0 32,20 A29,29 0 1,1 8,-34 Z" fill="{C["gold"]}" opacity="0.25"/>'
        f'<animateTransform attributeName="transform" type="translate" values="{mx},{my};{mx},{my-3};{mx},{my}" dur="7s" repeatCount="indefinite"/>'
        f"</g>"
    )

    # Drifting painterly anime clouds
    b.append(
        f'<g opacity="0.65">'
        f'{cloud_cluster(130, 195, 200, "#352154", "#e39ba6", 1.15)}'
        f'{cloud_cluster(620, 182, 200, "#301d4f", "#f0a9a8", 1.0)}'
        f'<animateTransform attributeName="transform" type="translate" values="-18,0;22,0;-18,0" dur="22s" repeatCount="indefinite"/>'
        f"</g>"
    )
    b.append(
        f'<g opacity="0.45">'
        f'{cloud_cluster(370, 212, 200, "#41265c", "#f7bd9e", 1.25)}'
        f'<animateTransform attributeName="transform" type="translate" values="16,0;-20,0;16,0" dur="26s" repeatCount="indefinite"/>'
        f"</g>"
    )

    # Distant graceful snow-capped mountain (Fuji-inspired silhouette)
    b.append(
        '<path d="M540,282 Q625,252 676,192 L702,192 Q752,252 848,282 Z" fill="#2c1d4a" opacity="0.58"/>'
        '<path d="M668,202 L676,192 L702,192 L710,202 Q700,209 694,201 Q688,212 682,201 Q675,209 668,202 Z" fill="#f5d5ea" opacity="0.48"/>'
    )

    # Atmospheric mist band
    b.append(f'<rect x="0" y="246" width="{W}" height="64" fill="{C["pink"]}" opacity="0.09"/>')

    # Far & mid rolling mountain ridges
    b.append(
        '<path d="M0,268 Q120,214 250,256 Q370,224 495,264 Q640,218 790,246 Q890,226 960,254 L960,360 L0,360 Z" fill="#1d1436"/>'
    )
    b.append(
        '<path d="M0,294 Q170,252 330,290 Q495,268 650,282 Q805,232 960,262 L960,360 L0,360 Z" fill="#120f26"/>'
    )

    # Valley city lights (twinkling tiny warm bokeh)
    rng = random.Random(21)
    for i in range(44):
        cx = rng.uniform(110, 560)
        cy = rng.uniform(284, 326)
        col = (C["gold"], C["copper"], C["pink"], C["cyan"])[i % 4]
        r = rng.uniform(0.9, 1.9)
        if i % 4 == 0:
            b.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{col}" opacity="0.7">'
                f'<animate attributeName="opacity" values="0.3;0.95;0.3" dur="{2.5 + (i % 4) * 0.8:.1f}s" repeatCount="indefinite"/>'
                f"</circle>"
            )
        else:
            b.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{col}" opacity="0.58"/>')

    # Calm reflective lower horizon water & grass edge
    b.append(
        '<path d="M0,318 Q240,308 480,316 Q720,306 960,318 L960,360 L0,360 Z" fill="#0b0b1a"/>'
        f'<line x1="0" y1="318" x2="{W}" y2="318" stroke="{C["pink"]}" stroke-width="0.9" opacity="0.22"/>'
    )
    # Soft water shimmer lines
    for wi, (wx, wy, ww) in enumerate([(220, 330, 80), (410, 342, 110), (680, 334, 95), (810, 346, 65)]):
        b.append(
            f'<line x1="{wx}" y1="{wy}" x2="{wx+ww}" y2="{wy}" stroke="{C["copper"] if wi % 2 == 0 else C["pink"]}" '
            f'stroke-width="1.4" stroke-linecap="round" opacity="0.26">'
            f'<animate attributeName="opacity" values="0.12;0.38;0.12" dur="{3.2 + wi * 0.6:.1f}s" repeatCount="indefinite"/>'
            f"</line>"
        )

    # Classic Japanese Torii Gate on right hillside ridge
    tx, ty = 786, 200
    b.append(
        f'<g transform="translate({tx},{ty})">'
        # Soft backlight glow behind torii
        f'<ellipse cx="52" cy="48" rx="68" ry="44" fill="{C["crimson"]}" opacity="0.18"/>'
        # Pillars
        f'<rect x="20" y="18" width="10" height="82" fill="url(#toriiGrad)"/>'
        f'<rect x="74" y="18" width="10" height="82" fill="url(#toriiGrad)"/>'
        # Pillar bases
        f'<rect x="17" y="88" width="16" height="14" rx="2" fill="#181228"/>'
        f'<rect x="71" y="88" width="16" height="14" rx="2" fill="#181228"/>'
        # Lower tie beam (nuki)
        f'<rect x="8" y="34" width="88" height="8" rx="1.5" fill="url(#toriiGrad)"/>'
        # Center plaque (gakuzuka)
        f'<rect x="46" y="18" width="12" height="18" rx="1.5" fill="#1e1530" stroke="{C["gold"]}" stroke-width="1.2"/>'
        f'<circle cx="52" cy="27" r="2.2" fill="{C["gold"]}"/>'
        # Upper curved lintel (kasagi)
        f'<path d="M-8,8 Q52,18 112,8 L108,19 Q52,25 -4,19 Z" fill="url(#toriiGrad)"/>'
        f'<path d="M-12,4 Q52,16 116,4 L112,11 Q52,21 -8,11 Z" fill="#1d1229"/>'
        f"</g>"
    )

    # Stone lantern (Tōrō) beside torii gate with breathing amber glow
    lx, ly = 758, 256
    b.append(
        f'<g transform="translate({lx},{ly})">'
        f'<circle cx="10" cy="14" r="38" fill="url(#stoneGlow)">'
        f'<animate attributeName="opacity" values="0.65;1;0.65" dur="3.6s" repeatCount="indefinite"/>'
        f"</circle>"
        f'<rect x="6" y="22" width="8" height="22" fill="#2c2640"/>'
        f'<rect x="2" y="42" width="16" height="5" rx="1.5" fill="#211c33"/>'
        f'<rect x="4" y="10" width="12" height="12" rx="1" fill="#2c2640"/>'
        f'<rect x="6.5" y="13" width="7" height="7" rx="1" fill="{C["gold"]}">'
        f'<animate attributeName="opacity" values="0.75;1;0.75" dur="2.8s" repeatCount="indefinite"/>'
        f"</rect>"
        f'<path d="M0,10 L10,1 L20,10 Z" fill="#241e38"/>'
        f"</g>"
    )

    # Graceful swaying sakura branch framing top-left corner
    b.append(
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" values="0 0 0;1.4 0 0;0 0 0" dur="6.8s" repeatCount="indefinite"/>'
        f'<path d="M-18,32 C52,28 112,56 178,44 C224,35 262,56 296,72" fill="none" stroke="#1c1126" stroke-width="11" stroke-linecap="round"/>'
        f'<path d="M72,42 C108,74 134,114 166,136" fill="none" stroke="#1c1126" stroke-width="6.5" stroke-linecap="round"/>'
        f'<path d="M168,45 C190,26 218,16 248,14" fill="none" stroke="#1c1126" stroke-width="5" stroke-linecap="round"/>'
        f'<path d="M16,86 C58,104 82,134 102,162" fill="none" stroke="#1c1126" stroke-width="5" stroke-linecap="round"/>'
        # Rich layered cherry blossom clusters
        + "".join([
            sakura_flower(42, 24, 18, "#f0a6cb", C["gold"], 0.92),
            sakura_flower(78, 38, 22, C["pink"], C["gold"], 0.95),
            sakura_flower(118, 28, 16, "#ffe0f0", C["copper"], 0.92),
            sakura_flower(148, 52, 20, C["sakura"], C["gold"], 0.95),
            sakura_flower(192, 42, 17, C["pink"], C["gold"], 0.92),
            sakura_flower(222, 24, 14, "#ffe6f4", C["gold"], 0.90),
            sakura_flower(252, 50, 15, C["mauve"], C["pink"], 0.88),
            sakura_flower(286, 68, 13, C["pink"], C["gold"], 0.86),
            sakura_flower(122, 86, 15, C["pink"], C["gold"], 0.90),
            sakura_flower(158, 126, 16, "#ffe0f0", C["copper"], 0.88),
            sakura_flower(32, 66, 16, C["mauve"], C["pink"], 0.88),
            sakura_flower(62, 102, 14, C["sakura"], C["gold"], 0.88),
            sakura_flower(96, 146, 12, C["pink"], C["gold"], 0.82),
            sakura_flower(20, 18, 15, "#f5c2e7", C["gold"], 0.9),
            sakura_flower(184, 72, 11, "#ffe6f4", C["gold"], 0.85),
        ])
        + "</g>"
    )

    # Small right hanging blossom branch tip
    b.append(
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" values="0 960 0;-1.2 960 0;0 960 0" dur="7.6s" repeatCount="indefinite"/>'
        f'<path d="M978,12 C930,28 892,22 864,44" fill="none" stroke="#1c1126" stroke-width="6" stroke-linecap="round"/>'
        + sakura_flower(930, 26, 16, C["pink"], C["gold"], 0.9)
        + sakura_flower(896, 28, 13, "#ffe0f0", C["copper"], 0.86)
        + sakura_flower(868, 44, 11, C["mauve"], C["pink"], 0.84)
        + "</g>"
    )

    # Center atmospheric scrim for crisp readable typography
    b.append(f'<ellipse cx="480" cy="175" rx="340" ry="130" fill="url(#centerScrim)"/>')

    # Foreground spirit orbs / fireflies
    b.append(fireflies(12, 40, W - 40, 240, 330, seed=19))

    # Drifting sakura petals
    b.append(drifting_petals(18, W, H, seed=13, min_scale=0.5, max_scale=1.05, min_dur=6.2, max_dur=11.5))

    # --- CENTER ANIME TITLE OVERLAY ---
    # Eyebrow pill with shimmer sweep
    b.append(
        f'<rect x="330" y="42" width="300" height="32" rx="16" fill="url(#pillBg)" stroke="{C["pink"]}" stroke-opacity="0.65" stroke-width="1.2"/>'
        f'<g clip-path="url(#badgeClip)">'
        f'<rect x="240" y="42" width="90" height="32" fill="url(#shimmerBar)" transform="skewX(-20)">'
        f'<animate attributeName="x" values="240;720;720" keyTimes="0;0.45;1" dur="5.8s" repeatCount="indefinite"/>'
        f"</rect></g>"
        + sakura_flower(352, 58, 7.5, C["pink"], C["gold"], 0.98)
        + f'<text x="488" y="62.5" text-anchor="middle" font-family="{FONT_JP}" font-size="11.5" font-weight="600" letter-spacing="2.2" fill="{C["gold"]}">'
          f'開発者  •  PLAYER 01  •  LV.{lv}</text>'
    )

    # Katakana whisper above name
    b.append(
        f'<text x="480" y="106" text-anchor="middle" font-family="{FONT_JP}" font-size="15" font-weight="600" letter-spacing="10" fill="{C["pink"]}" opacity="0.92">'
        f'ニシャント</text>'
    )

    # Giant glowing anime hero name
    b.append(
        f'<text x="480" y="182" text-anchor="middle" font-family="{FONT_SANS}" font-size="82" font-weight="900" letter-spacing="12" '
        f'fill="#1c1130" opacity="0.55" transform="translate(0,4)">{esc(name)}</text>'
        f'<text x="480" y="182" text-anchor="middle" font-family="{FONT_SANS}" font-size="82" font-weight="900" letter-spacing="12" '
        f'fill="url(#titleGrad)" filter="url(#softGlow)">{esc(name)}</text>'
    )
    # Flanking anime sparkles next to title
    b.append(
        f'<path d="{sparkle_path(11, 2.2)}" transform="translate(198,148)" fill="{C["gold"]}">'
        f'<animate attributeName="opacity" values="0.35;1;0.35" dur="2.6s" repeatCount="indefinite"/>'
        f"</path>"
        f'<path d="{sparkle_path(11, 2.2)}" transform="translate(762,148)" fill="{C["cyan"]}">'
        f'<animate attributeName="opacity" values="1;0.35;1" dur="2.6s" repeatCount="indefinite"/>'
        f"</path>"
    )

    # Subtitle line with crisp flanking sparkles (zero overlap!)
    b.append(
        f'<text x="480" y="218" text-anchor="middle" font-family="{FONT_SANS}" font-size="15.5" font-weight="600" letter-spacing="3.8" fill="{C["cyan"]}">'
        f'STUDENT  ✦  LINUX RICER  ✦  OMARCHY BUILDER</text>'
        f'<rect x="752" y="205" width="3" height="16" rx="1.5" fill="{C["pink"]}">'
        f'<animate attributeName="opacity" values="1;1;0;0" dur="1.15s" repeatCount="indefinite"/>'
        f"</rect>"
    )

    # Bottom glowing tech pills
    pills = [
        ("Arch Linux", C["sky"]),
        ("Hyprland", C["cyan"]),
        ("Omarchy", C["mauve"]),
        ("Open Source", C["pink"]),
    ]
    pw, pgap = 122, 12
    px0 = (W - (len(pills) * pw + (len(pills) - 1) * pgap)) // 2
    for i, (label, col) in enumerate(pills):
        px = px0 + i * (pw + pgap)
        b.append(
            f'<rect x="{px}" y="246" width="{pw}" height="28" rx="14" fill="#13122b" fill-opacity="0.82" stroke="{col}" stroke-opacity="0.65" stroke-width="1.1"/>'
            f'<circle cx="{px + 15}" cy="260" r="3" fill="{col}">'
            f'<animate attributeName="opacity" values="0.45;1;0.45" dur="{2.2 + i * 0.4:.1f}s" repeatCount="indefinite"/>'
            f"</circle>"
            f'<text x="{px + pw / 2 + 5}" y="264" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" letter-spacing="0.6" fill="{C["text"]}">{esc(label)}</text>'
        )

    # Subtle outer anime frame & ornamental corner brackets
    b.append(
        f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="21" fill="none" stroke="url(#frameGrad)" stroke-width="2.2"/>'
        f'<rect x="9" y="9" width="{W - 18}" height="{H - 18}" rx="15" fill="none" stroke="{C["text"]}" stroke-opacity="0.14" stroke-width="1"/>'
    )
    for (cx, cy, sx, sy) in [(22, 22, 1, 1), (W - 22, 22, -1, 1), (22, H - 22, 1, -1), (W - 22, H - 22, -1, -1)]:
        b.append(
            f'<path d="M{cx},{cy + 14*sy} L{cx},{cy} L{cx + 14*sx},{cy}" fill="none" stroke="{C["gold"]}" stroke-width="2" stroke-linecap="round" opacity="0.72"/>'
        )

    b.append("</g>")
    return svg_doc(W, H, defs, "".join(b), f"{name} — Anime Twilight GitHub Banner")


# ---------------------------------------------------------------------------
# 2. Section Dividers — Animated Japanese Chapter Ribbons
# ---------------------------------------------------------------------------
def make_divider(title: str, jp: str, accent: str) -> str:
    W, H = 960, 52
    defs = f"""
  <linearGradient id="divLine" gradientUnits="userSpaceOnUse" x1="20" y1="0" x2="{W - 20}" y2="0">
    <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
    <stop offset="22%" stop-color="{accent}" stop-opacity="0.72"/>
    <stop offset="50%" stop-color="{C["pink"]}" stop-opacity="0.95"/>
    <stop offset="78%" stop-color="{accent}" stop-opacity="0.72"/>
    <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="plateBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#191836"/>
    <stop offset="100%" stop-color="#101124"/>
  </linearGradient>
"""
    pw = max(270, len(title) * 12 + 120)
    px = (W - pw) // 2
    cy = H // 2
    b = (
        f'<rect x="20" y="{cy - 1}" width="{W - 40}" height="2" rx="1" fill="url(#divLine)"/>'
        # Traveling sparkle orb
        f'<g>'
        f'<circle cx="0" cy="0" r="6" fill="{accent}" opacity="0.28"/>'
        f'<circle cx="0" cy="0" r="2.6" fill="#ffffff"/>'
        f'<animateMotion path="M40,{cy} L{W - 40},{cy}" dur="6.4s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="6.4s" repeatCount="indefinite"/>'
        f"</g>"
        # Frosted pill plate
        f'<rect x="{px}" y="6" width="{pw}" height="40" rx="20" fill="url(#plateBg)" stroke="{accent}" stroke-width="1.5" stroke-opacity="0.82"/>'
        # Left slowly rotating sakura blossom
        f'<g transform="translate({px + 25},{cy})">'
        f'<g>{sakura_flower(0, 0, 8.5, accent, C["gold"], 0.96)}'
        f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="14s" repeatCount="indefinite"/></g>'
        f"</g>"
        # Right slowly counter-rotating sakura blossom
        f'<g transform="translate({px + pw - 25},{cy})">'
        f'<g>{sakura_flower(0, 0, 8.5, C["pink"], C["gold"], 0.96)}'
        f'<animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="14s" repeatCount="indefinite"/></g>'
        f"</g>"
        # Japanese subtitle + crisp uppercase title
        f'<text x="{W/2}" y="22" text-anchor="middle" font-family="{FONT_JP}" font-size="9.5" font-weight="600" letter-spacing="3.2" fill="{accent}" opacity="0.9">{esc(jp)}</text>'
        f'<text x="{W/2}" y="38.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" font-weight="800" letter-spacing="3.2" fill="{C["text"]}">{esc(title)}</text>'
    )
    return svg_doc(W, H, defs, b, title)


# ---------------------------------------------------------------------------
# 3. Character Profile Card — Vector Anime Avatar + Animated Stat Bars
# ---------------------------------------------------------------------------
def make_player_card(stats: dict) -> str:
    W, H = 960, 296
    name = stats.get("name", "Nishant").upper()
    joined = stats.get("joined_year", "2025")
    stars = stats.get("total_stars", 0)
    commits = stats.get("total_commits", 0)
    contribs = stats.get("total_contributions", 0)
    rank = "S-RANK" if stars >= 100 else "A-RANK"

    defs = f"""
  <linearGradient id="cardBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#151530"/>
    <stop offset="55%" stop-color="#111126"/>
    <stop offset="100%" stop-color="#191331"/>
  </linearGradient>
  <linearGradient id="cardBorder" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{C["pink"]}" stop-opacity="0.85"/>
    <stop offset="50%" stop-color="{C["mauve"]}" stop-opacity="0.65"/>
    <stop offset="100%" stop-color="{C["cyan"]}" stop-opacity="0.8"/>
  </linearGradient>
  <linearGradient id="avatarSky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#120f2b"/>
    <stop offset="55%" stop-color="#2b1b52"/>
    <stop offset="100%" stop-color="#6c3a6e"/>
  </linearGradient>
  <linearGradient id="hairGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#2f2a57"/>
    <stop offset="60%" stop-color="#191630"/>
    <stop offset="100%" stop-color="#0f0e21"/>
  </linearGradient>
  <linearGradient id="hoodieGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#2f3057"/>
    <stop offset="100%" stop-color="#181832"/>
  </linearGradient>
  <linearGradient id="hpGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{C["coral"]}"/>
    <stop offset="100%" stop-color="{C["pink"]}"/>
  </linearGradient>
  <linearGradient id="mpGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{C["sky"]}"/>
    <stop offset="100%" stop-color="{C["cyan"]}"/>
  </linearGradient>
  <linearGradient id="xpGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{C["mint"]}"/>
    <stop offset="100%" stop-color="{C["gold"]}"/>
  </linearGradient>
  <linearGradient id="rankBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#3a2842"/>
    <stop offset="100%" stop-color="#241a33"/>
  </linearGradient>
  <linearGradient id="barShine" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
    <stop offset="50%" stop-color="#ffffff" stop-opacity="0.45"/>
    <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="cardClip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20"/></clipPath>
  <clipPath id="avatarClip"><rect x="26" y="24" width="212" height="248" rx="16"/></clipPath>
"""

    b: list[str] = ['<g clip-path="url(#cardClip)">']
    # Base card + subtle ambient glows
    b.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20" fill="url(#cardBg)"/>')
    b.append(f'<circle cx="135" cy="95" r="145" fill="{C["pink"]}" opacity="0.08"/>')
    b.append(f'<circle cx="840" cy="240" r="170" fill="{C["cyan"]}" opacity="0.07"/>')
    # Faint anime kanji watermark
    b.append(
        f'<text x="920" y="258" text-anchor="end" font-family="{FONT_JP}" font-size="112" font-weight="900" fill="{C["mauve"]}" opacity="0.045">開発者</text>'
    )

    # --- LEFT: Hand-crafted Vector Anime Developer Portrait ---
    ax, ay, aw, ah = 26, 24, 212, 248
    b.append(f'<g clip-path="url(#avatarClip)">')
    b.append(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" fill="url(#avatarSky)"/>')
    # Soft moonlit window bokeh behind character
    b.append(f'<circle cx="{ax + 162}" cy="{ay + 54}" r="38" fill="{C["pink"]}" opacity="0.18"/>')
    b.append(f'<circle cx="{ax + 162}" cy="{ay + 54}" r="18" fill="#fff3d6" opacity="0.88"/>')
    b.append(f'<circle cx="{ax + 44}" cy="{ay + 82}" r="14" fill="{C["cyan"]}" opacity="0.16"/>')
    b.append(f'<circle cx="{ax + 174}" cy="{ay + 148}" r="18" fill="{C["copper"]}" opacity="0.16"/>')
    b.append(twinkling_stars(14, ax + 12, ax + aw - 12, ay + 12, ay + 140, seed=31))

    # Anime character centered at (132, 165) — subtle breathing float
    ch_x, ch_y = 132, 166
    b.append(
        f'<g transform="translate({ch_x},{ch_y})">'
        f'<g>'
        f'<animateTransform attributeName="transform" type="translate" values="0,0;0,-3;0,0" dur="3.8s" repeatCount="indefinite"/>'
        # Back hoodie & shoulders
        f'<path d="M-74,108 C-70,56 -44,34 -22,30 L22,30 C44,34 70,56 74,108 Z" fill="url(#hoodieGrad)"/>'
        f'<path d="M-74,108 C-70,56 -44,34 -22,30" fill="none" stroke="{C["mauve"]}" stroke-width="2" opacity="0.55"/>'
        f'<path d="M74,108 C70,56 44,34 22,30" fill="none" stroke="{C["cyan"]}" stroke-width="2" opacity="0.55"/>'
        # Inner hoodie collar glow + drawstrings
        f'<path d="M-24,32 Q0,54 24,32 Q12,62 0,66 Q-12,62 -24,32 Z" fill="#121024"/>'
        f'<path d="M-21,36 Q0,54 21,36" fill="none" stroke="{C["pink"]}" stroke-width="1.8" opacity="0.72"/>'
        f'<line x1="-10" y1="54" x2="-12" y2="82" stroke="{C["pink"]}" stroke-width="1.6" stroke-linecap="round" opacity="0.8"/>'
        f'<line x1="10" y1="54" x2="12" y2="82" stroke="{C["cyan"]}" stroke-width="1.6" stroke-linecap="round" opacity="0.8"/>'
        # Neck + subtle warm shadow
        f'<path d="M-12,12 L12,12 L14,40 Q0,48 -14,40 Z" fill="#efc5b2"/>'
        f'<path d="M-12,12 L12,12 L12,24 Q0,31 -12,24 Z" fill="#d99f8c" opacity="0.55"/>'
        # Back hair silhouette
        f'<path d="M-44,-14 C-54,-46 -32,-80 0,-80 C34,-80 56,-46 46,-12 C48,8 36,22 24,18 L-24,18 C-36,22 -48,8 -44,-14 Z" fill="#141226"/>'
        # Over-ear headphone band (behind top tufts)
        f'<path d="M-41,-18 C-46,-68 46,-68 41,-18" fill="none" stroke="#2c2e50" stroke-width="8" stroke-linecap="round"/>'
        f'<path d="M-41,-18 C-46,-68 46,-68 41,-18" fill="none" stroke="{C["cyan"]}" stroke-width="1.6" stroke-linecap="round" opacity="0.75"/>'
        # Face oval
        f'<path d="M-32,-26 C-34,4 -18,22 0,24 C18,22 34,4 32,-26 C30,-52 16,-60 0,-60 C-16,-60 -30,-52 -32,-26 Z" fill="#f7d7c6"/>'
        # Soft blush & anime nose highlight
        f'<ellipse cx="-18" cy="1" rx="6.5" ry="3.2" fill="{C["coral"]}" opacity="0.28"/>'
        f'<ellipse cx="18" cy="1" rx="6.5" ry="3.2" fill="{C["coral"]}" opacity="0.28"/>'
        f'<path d="M-1,-1 L1,3.5" fill="none" stroke="#c98e7b" stroke-width="1.4" stroke-linecap="round"/>'
        # Calm confident half-smile
        f'<path d="M-6,10.5 Q1,14.5 8,9.5" fill="none" stroke="#8f5452" stroke-width="1.8" stroke-linecap="round"/>'
        # Detailed anime eyes centered around local y=0 so vertical blink squashes cleanly in place!
        f'<g transform="translate(0,-9)">'
        f'<g>'
        f'<ellipse cx="-14" cy="0" rx="7.2" ry="8" fill="#1c1630"/>'
        f'<ellipse cx="14" cy="0" rx="7.2" ry="8" fill="#1c1630"/>'
        # Iris gradient-style layering
        f'<ellipse cx="-14" cy="0.8" rx="5.5" ry="6.2" fill="#5e3e94"/>'
        f'<ellipse cx="14" cy="0.8" rx="5.5" ry="6.2" fill="#5e3e94"/>'
        f'<ellipse cx="-14" cy="3" rx="4.2" ry="3" fill="{C["cyan"]}" opacity="0.75"/>'
        f'<ellipse cx="14" cy="3" rx="4.2" ry="3" fill="{C["cyan"]}" opacity="0.75"/>'
        f'<circle cx="-14" cy="0.5" r="2.8" fill="#110d20"/>'
        f'<circle cx="14" cy="0.5" r="2.8" fill="#110d20"/>'
        # Catchlights
        f'<circle cx="-11.5" cy="-3" r="2.3" fill="#ffffff"/>'
        f'<circle cx="16.5" cy="-3" r="2.3" fill="#ffffff"/>'
        f'<circle cx="-16" cy="4" r="1.2" fill="{C["pink"]}"/>'
        f'<circle cx="12" cy="4" r="1.2" fill="{C["pink"]}"/>'
        # Upper eyelashes
        f'<path d="M-23,-4 Q-14,-11 -5,-4" fill="none" stroke="#161126" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M5,-4 Q14,-11 23,-4" fill="none" stroke="#161126" stroke-width="2.6" stroke-linecap="round"/>'
        f'<animateTransform attributeName="transform" type="scale" values="1 1;1 1;1 0.08;1 1;1 1" '
        f'keyTimes="0;0.90;0.93;0.96;1" dur="4.4s" additive="sum" repeatCount="indefinite"/>'
        f"</g></g>"
        # Eyebrows
        f'<path d="M-22,-23 Q-14,-26 -7,-22" fill="none" stroke="#241c3d" stroke-width="2" stroke-linecap="round"/>'
        f'<path d="M7,-22 Q14,-26 22,-23" fill="none" stroke="#241c3d" stroke-width="2" stroke-linecap="round"/>'
        # Dynamic front anime hair bangs + unified smooth top volume
        f'<path d="M-40,-16 C-45,-52 -26,-78 0,-80 C26,-78 45,-52 40,-16 '
        f'L32,-34 L25,-12 L14,-36 L6,-15 L-3,-38 L-14,-14 L-23,-36 L-33,-14 Z" fill="url(#hairGrad)"/>'
        # Subtle side-swept ahoge strand
        f'<path d="M-4,-76 Q8,-92 20,-80 Q8,-84 -2,-73 Z" fill="#2c2652"/>'
        # Hair rim highlights (lavender & cyan anime gloss)
        f'<path d="M-28,-48 Q-12,-60 6,-56" fill="none" stroke="{C["pink"]}" stroke-width="2" stroke-linecap="round" opacity="0.55"/>'
        f'<path d="M14,-54 Q26,-48 32,-34" fill="none" stroke="{C["cyan"]}" stroke-width="2" stroke-linecap="round" opacity="0.6"/>'
        # Sleek over-ear headphone cups with pulsing LED rings
        f'<rect x="-46" y="-22" width="14" height="32" rx="7" fill="#1d1e36" stroke="#4c5182" stroke-width="1.6"/>'
        f'<rect x="32" y="-22" width="14" height="32" rx="7" fill="#1d1e36" stroke="#4c5182" stroke-width="1.6"/>'
        f'<circle cx="-39" cy="-6" r="4" fill="none" stroke="{C["cyan"]}" stroke-width="1.8">'
        f'<animate attributeName="opacity" values="0.45;1;0.45" dur="2.4s" repeatCount="indefinite"/>'
        f"</circle>"
        f'<circle cx="39" cy="-6" r="4" fill="none" stroke="{C["pink"]}" stroke-width="1.8">'
        f'<animate attributeName="opacity" values="1;0.45;1" dur="2.4s" repeatCount="indefinite"/>'
        f"</circle>"
        f"</g></g>"
    )

    # Small falling petals inside portrait window
    b.append(drifting_petals(4, aw + 40, ah, seed=55, min_scale=0.38, max_scale=0.62, min_dur=5.8, max_dur=8.5, opacity=0.82))

    # Bottom status pill inside portrait
    b.append(
        f'<rect x="{ax + 24}" y="{ay + ah - 36}" width="{aw - 48}" height="24" rx="12" fill="#0d0e20" fill-opacity="0.86" stroke="{C["mint"]}" stroke-opacity="0.55" stroke-width="1"/>'
        f'<circle cx="{ax + 40}" cy="{ay + ah - 24}" r="3.4" fill="{C["mint"]}">'
        f'<animate attributeName="opacity" values="0.4;1;0.4" dur="1.9s" repeatCount="indefinite"/>'
        f"</circle>"
        f'<text x="{ax + aw / 2 + 6}" y="{ay + ah - 20}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" font-weight="700" fill="{C["text"]}">ONLINE • EST.{joined}</text>'
    )
    b.append("</g>")

    # Avatar glowing border + orbiting sparkle dots
    b.append(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="16" fill="none" stroke="url(#cardBorder)" stroke-width="2.2"/>')
    b.append(
        f'<path d="{sparkle_path(7, 1.5)}" transform="translate({ax + 12},{ay + 12})" fill="{C["gold"]}">'
        f'<animate attributeName="opacity" values="0.3;1;0.3" dur="2.8s" repeatCount="indefinite"/>'
        f"</path>"
    )
    b.append(sakura_flower(ax + aw - 8, ay + 12, 10, C["pink"], C["gold"], 0.96))

    # --- RIGHT: Anime RPG Status Panel ---
    rx = 262
    rw = W - rx - 28

    # Name row
    b.append(
        f'<text x="{rx}" y="46" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="2" fill="{C["muted"]}">CHARACTER SHEET</text>'
        f'<text x="{rx}" y="82" font-family="{FONT_SANS}" font-size="34" font-weight="900" letter-spacing="2.5" fill="{C["text"]}">{esc(name)}</text>'
        f'<text x="{rx + len(name) * 24 + 22}" y="79" font-family="{FONT_JP}" font-size="14" font-weight="600" letter-spacing="4" fill="{C["pink"]}" opacity="0.9">ニシャント</text>'
    )

    # S-Rank Crest Badge
    bx = W - 168
    b.append(
        f'<rect x="{bx}" y="38" width="140" height="40" rx="12" fill="url(#rankBg)" stroke="{C["gold"]}" stroke-width="1.6"/>'
        + mini_icon("star", bx + 24, 58, C["gold"], 1.15)
        + f'<text x="{bx + 82}" y="63" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" font-weight="900" letter-spacing="1.8" fill="{C["gold"]}">{rank}</text>'
    )

    # Class / Guild info chips
    chips = [
        ("CLASS", "Student · Linux Ricer", C["pink"], 212),
        ("GUILD", "Omarchy + Hyprland", C["cyan"], 210),
        ("OS", "Arch Linux", C["sky"], 136),
    ]
    cx = rx
    for tag, val, col, cw in chips:
        b.append(
            f'<rect x="{cx}" y="98" width="{cw}" height="28" rx="8" fill="{C["slot"]}" stroke="{col}" stroke-opacity="0.45" stroke-width="1"/>'
            f'<text x="{cx + 11}" y="116" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{col}">{tag}</text>'
            f'<text x="{cx + (52 if tag != "OS" else 34)}" y="116" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{C["text"]}">{esc(val)}</text>'
        )
        cx += cw + 10

    # Animated Liquid-Fill Stat Bars
    def liquid_bar(y: int, tag: str, label: str, val_text: str, ratio: float, grad_id: str, accent: str, icon_kind: str, delay: float) -> str:
        bx0 = rx + 118
        bw = 420
        bh = 16
        fill_w = max(28, min(bw, round(bw * ratio)))
        cid = f"barClip_{tag}"
        return (
            mini_icon(icon_kind, rx + 9, y + 8, accent, 0.92)
            + f'<text x="{rx + 25}" y="{y + 12.5}" font-family="{FONT_MONO}" font-size="12" font-weight="800" fill="{accent}">{tag}</text>'
            + f'<text x="{rx + 53}" y="{y + 12}" font-family="{FONT_SANS}" font-size="11" font-weight="600" fill="{C["muted"]}">{label}</text>'
            + f'<rect x="{bx0}" y="{y}" width="{bw}" height="{bh}" rx="8" fill="#0d0e20" stroke="{C["border"]}" stroke-width="1"/>'
            + f'<clipPath id="{cid}"><rect x="{bx0 + 1}" y="{y + 1}" width="{fill_w - 2}" height="{bh - 2}" rx="7"/></clipPath>'
            + f'<rect x="{bx0 + 1}" y="{y + 1}" width="{fill_w - 2}" height="{bh - 2}" rx="7" fill="url(#{grad_id})">'
              f'<animate attributeName="width" from="0" to="{fill_w - 2}" dur="1.1s" begin="{delay:.2f}s" fill="freeze"/>'
              f"</rect>"
            # Continuous glossy light shimmer across filled bar
            + f'<g clip-path="url(#{cid})">'
              f'<rect x="{bx0 - 90}" y="{y}" width="80" height="{bh}" fill="url(#barShine)" transform="skewX(-18)">'
              f'<animate attributeName="x" values="{bx0 - 90};{bx0 + bw + 40};{bx0 + bw + 40}" keyTimes="0;0.5;1" dur="4.2s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
              f"</rect></g>"
            + f'<text x="{bx0 + bw + 14}" y="{y + 12.5}" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{C["text"]}">{esc(val_text)}</text>'
        )

    b.append(liquid_bar(144, "HP", "STARS", f"{stars} ★", min(1.0, stars / 250), "hpGrad", C["coral"], "heart", 0.0))
    b.append(liquid_bar(172, "MP", "COMMITS", f"{commits}", min(1.0, commits / 750), "mpGrad", C["cyan"], "bolt", 0.15))
    b.append(liquid_bar(200, "XP", "CONTRIB", f"{contribs}", min(1.0, contribs / 800), "xpGrad", C["mint"], "star", 0.30))

    # Visual Novel Dialogue Box
    dy = 232
    b.append(
        f'<rect x="{rx}" y="{dy}" width="{rw}" height="42" rx="11" fill="#0d0e22" fill-opacity="0.92" stroke="{C["border"]}" stroke-width="1.2"/>'
        f'<rect x="{rx}" y="{dy + 6}" width="4" height="30" rx="2" fill="{C["pink"]}"/>'
        f'<text x="{rx + 18}" y="{dy + 26}" font-family="{FONT_SANS}" font-size="13.5" font-style="italic" font-weight="500" fill="{C["gold"]}">'
        f'“If it’s not rounded &amp; dark, is it even a rice?”</text>'
        f'<text x="{rx + rw - 24}" y="{dy + 26}" text-anchor="middle" font-family="{FONT_SANS}" font-size="14" fill="{C["pink"]}">▼'
        f'<animate attributeName="opacity" values="1;0.25;1" dur="1.15s" repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="translate" values="0,0;0,3;0,0" dur="1.15s" repeatCount="indefinite"/>'
        f"</text>"
    )

    # Outer frame
    b.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20" fill="none" stroke="url(#cardBorder)" stroke-width="2"/>')
    b.append("</g>")
    return svg_doc(W, H, defs, "".join(b), "Character Sheet — Nishant")


# ---------------------------------------------------------------------------
# 4. Loadout & Tech Inventory — Animated Vector Relic Deck
# ---------------------------------------------------------------------------
def make_loadout() -> str:
    W, H = 960, 236
    defs = f"""
  <linearGradient id="deckBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#14142d"/>
    <stop offset="100%" stop-color="#0f1024"/>
  </linearGradient>
  <linearGradient id="deckBorder" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{C["cyan"]}" stop-opacity="0.78"/>
    <stop offset="50%" stop-color="{C["mauve"]}" stop-opacity="0.58"/>
    <stop offset="100%" stop-color="{C["pink"]}" stop-opacity="0.78"/>
  </linearGradient>
  <linearGradient id="kotlinGrad" x1="0" y1="1" x2="1" y2="0">
    <stop offset="0%" stop-color="#7f52ff"/>
    <stop offset="50%" stop-color="#c757bc"/>
    <stop offset="100%" stop-color="#f88909"/>
  </linearGradient>
"""
    b: list[str] = [
        f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20" fill="url(#deckBg)" stroke="url(#deckBorder)" stroke-width="2"/>'
    ]

    rows = [
        ("DAILY", "RIG", "日常装備", C["cyan"], [
            ("ARCH", "Arch Linux", C["sky"]),
            ("HYPRLAND", "Hyprland", C["cyan"]),
            ("OMARCHY", "Omarchy", C["mauve"]),
            ("NEOVIM", "Neovim", C["mint"]),
            ("SHELL", "Shell", C["gold"]),
            ("KITTY", "Kitty", C["copper"]),
        ]),
        ("TECH", "STACK", "開発技術", C["pink"], [
            ("TS", "TypeScript", C["sky"]),
            ("QML", "QML", C["mint"]),
            ("KOTLIN", "Kotlin", C["coral"]),
            ("PYTHON", "Python", C["gold"]),
            ("RUST", "Rust", C["copper"]),
            ("LUA", "Lua", C["lavender"]),
        ]),
    ]

    sw, sh, gap = 128, 92, 11
    sx0 = 114
    for r_idx, (t1, t2, jp, rcol, items) in enumerate(rows):
        ry = 20 + r_idx * 104
        # Left category pillar
        b.append(
            f'<rect x="18" y="{ry}" width="84" height="{sh}" rx="14" fill="#181936" stroke="{rcol}" stroke-opacity="0.6" stroke-width="1.4"/>'
            f'<text x="60" y="{ry + 30}" text-anchor="middle" font-family="{FONT_JP}" font-size="9" font-weight="600" letter-spacing="1.2" fill="{rcol}" opacity="0.88">{jp}</text>'
            f'<text x="60" y="{ry + 50}" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="800" letter-spacing="1.5" fill="{C["text"]}">{t1}</text>'
            f'<text x="60" y="{ry + 67}" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="800" letter-spacing="1.5" fill="{rcol}">{t2}</text>'
        )
        for i, (ikey, label, col) in enumerate(items):
            sx = sx0 + i * (sw + gap)
            delay = (r_idx * 0.5 + i * 0.25)
            # Slot card
            b.append(
                f'<rect x="{sx}" y="{ry}" width="{sw}" height="{sh}" rx="14" fill="{C["slot"]}" stroke="{col}" stroke-opacity="0.34" stroke-width="1.2"/>'
                # Top glowing accent bar
                f'<rect x="{sx + 22}" y="{ry}" width="{sw - 44}" height="3" rx="1.5" fill="{col}" opacity="0.85">'
                f'<animate attributeName="opacity" values="0.4;1;0.4" dur="3.4s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
                f"</rect>"
                # Circular aura badge
                f'<circle cx="{sx + sw / 2}" cy="{ry + 37}" r="22" fill="{col}" opacity="0.12">'
                f'<animate attributeName="r" values="21;23.5;21" dur="3.6s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
                f"</circle>"
                # Bobbing vector emblem
                f'<g>'
                f'<animateTransform attributeName="transform" type="translate" values="0,0;0,-2.5;0,0" dur="3.2s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
                + vector_loadout_icon(ikey, sx + sw / 2, ry + 37)
                + f'</g>'
                # Label
                f'<text x="{sx + sw / 2}" y="{ry + 76}" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" letter-spacing="0.4" fill="{C["text"]}">{esc(label)}</text>'
            )

    return svg_doc(W, H, defs, "".join(b), "Loadout & Tech Inventory")


# ---------------------------------------------------------------------------
# 5. Featured Quest Cards — 2-Column Anime Bounty Cards with Sheen Sweep
# ---------------------------------------------------------------------------
def make_quest_card(
    icon_key: str,
    jp_stamp: str,
    rank: str,
    rank_col: str,
    title: str,
    subtitle: str,
    lang: str,
    lang_col: str,
    stars: int,
    forks: int,
    delay: float = 0.0,
) -> str:
    W, H = 468, 146
    gid = f"q_{icon_key}"
    extra = f"{forks} fork" if forks == 1 else (f"{forks} forks" if forks > 1 else "open source")

    defs = f"""
  <linearGradient id="{gid}_bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#171633"/>
    <stop offset="100%" stop-color="#101124"/>
  </linearGradient>
  <radialGradient id="{gid}_aura" cx="16%" cy="50%" r="55%">
    <stop offset="0%" stop-color="{rank_col}" stop-opacity="0.24"/>
    <stop offset="100%" stop-color="{rank_col}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="{gid}_sheen" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
    <stop offset="50%" stop-color="#ffffff" stop-opacity="0.14"/>
    <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="{gid}_clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18"/></clipPath>
"""
    b: list[str] = [f'<g clip-path="url(#{gid}_clip)">']
    b.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="url(#{gid}_bg)"/>')
    b.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="url(#{gid}_aura)"/>')
    # Top accent glow edge
    b.append(f'<rect x="24" y="2" width="120" height="3" rx="1.5" fill="{rank_col}" opacity="0.9"/>')
    # Decorative Japanese kanji watermark
    b.append(
        f'<text x="{W - 18}" y="{H - 22}" text-anchor="end" font-family="{FONT_JP}" font-size="88" font-weight="900" fill="{rank_col}" opacity="0.06">{esc(jp_stamp)}</text>'
    )

    # Left glowing emblem medallion
    ex, ey = 58, 73
    b.append(
        f'<circle cx="{ex}" cy="{ey}" r="36" fill="#0f1024" stroke="{rank_col}" stroke-opacity="0.55" stroke-width="1.6"/>'
        f'<circle cx="{ex}" cy="{ey}" r="40" fill="none" stroke="{rank_col}" stroke-opacity="0.32" stroke-width="1.2" stroke-dasharray="6 8">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {ex} {ey}" to="360 {ex} {ey}" dur="18s" repeatCount="indefinite"/>'
        f"</circle>"
        + quest_icon(icon_key, ex, ey)
    )

    # Right details
    tx = 116
    # Rank pill
    b.append(
        f'<rect x="{tx}" y="22" width="76" height="22" rx="11" fill="{rank_col}"/>'
        f'<text x="{tx + 38}" y="37" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" font-weight="800" fill="{C["void"]}">{esc(rank)}</text>'
    )
    # Star pill top-right
    star_str = f"{stars}"
    spw = max(56, 36 + len(star_str) * 8)
    b.append(
        f'<rect x="{W - 22 - spw}" y="22" width="{spw}" height="22" rx="11" fill="#232042" stroke="{C["gold"]}" stroke-opacity="0.45" stroke-width="1"/>'
        + mini_icon("star", W - 22 - spw + 15, 33, C["gold"], 0.72)
        + f'<text x="{W - 22 - spw + 27}" y="37" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{C["gold"]}">{star_str}</text>'
    )

    # Title + subtitle
    b.append(
        f'<text x="{tx}" y="70" font-family="{FONT_SANS}" font-size="19" font-weight="800" letter-spacing="0.4" fill="{C["text"]}">{esc(title)}</text>'
        f'<text x="{tx}" y="92" font-family="{FONT_SANS}" font-size="11.8" font-weight="500" fill="{C["subtext"]}">{esc(subtitle)}</text>'
    )

    # Bottom metadata strip
    b.append(f'<line x1="{tx}" y1="106" x2="{W - 22}" y2="106" stroke="{C["border"]}" stroke-opacity="0.65" stroke-width="1"/>')
    b.append(
        f'<circle cx="{tx + 6}" cy="122" r="4.2" fill="{lang_col}"/>'
        f'<text x="{tx + 17}" y="126" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{lang_col}">{esc(lang)}</text>'
        f'<text x="{W - 22}" y="126" text-anchor="end" font-family="{FONT_MONO}" font-size="10.8" font-weight="600" fill="{C["muted"]}">{esc(extra)}</text>'
    )

    # Diagonal anime sheen sweep
    b.append(
        f'<rect x="-140" y="0" width="95" height="{H}" fill="url(#{gid}_sheen)" transform="skewX(-22)">'
        f'<animate attributeName="x" values="-140;600;600" keyTimes="0;0.34;1" dur="7.2s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
        f"</rect>"
    )

    # Outer border
    b.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="none" stroke="{rank_col}" stroke-opacity="0.68" stroke-width="1.6"/>')
    b.append("</g>")
    return svg_doc(W, H, defs, "".join(b), f"Quest: {title}")


# ---------------------------------------------------------------------------
# 6. Stats HUD — Anime Stat Cards + Sakura Contribution Garden + Languages
# ---------------------------------------------------------------------------
def make_stats_hud(stats: dict) -> str:
    W, H = 960, 362
    defs = f"""
  <linearGradient id="hudBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#14142d"/>
    <stop offset="100%" stop-color="#0f1024"/>
  </linearGradient>
  <linearGradient id="hudBorder" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{C["mint"]}" stop-opacity="0.7"/>
    <stop offset="50%" stop-color="{C["mauve"]}" stop-opacity="0.6"/>
    <stop offset="100%" stop-color="{C["pink"]}" stop-opacity="0.78"/>
  </linearGradient>
  <linearGradient id="scanBeam" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{C["pink"]}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{C["pink"]}" stop-opacity="0.18"/>
    <stop offset="100%" stop-color="{C["pink"]}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="calClip"><rect x="34" y="140" width="892" height="114" rx="8"/></clipPath>
"""
    b: list[str] = [
        f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20" fill="url(#hudBg)" stroke="url(#hudBorder)" stroke-width="2"/>'
    ]

    # Top row: 4 Stat Score Cards
    tiles = [
        ("TOTAL STARS", str(stats["total_stars"]), C["gold"], "star"),
        ("COMMITS", str(stats["total_commits"]), C["cyan"], "bolt"),
        ("PUBLIC REPOS", str(stats["repos_count"]), C["mauve"], "repo"),
        ("FOLLOWERS", str(stats["followers"]), C["pink"], "users"),
    ]
    tw, gap = 220, 12
    for i, (lbl, val, col, ikind) in enumerate(tiles):
        tx = 22 + i * (tw + gap)
        b.append(
            f'<rect x="{tx}" y="20" width="{tw}" height="74" rx="14" fill="{C["slot"]}" stroke="{col}" stroke-opacity="0.52" stroke-width="1.3"/>'
            f'<rect x="{tx + 24}" y="20" width="{tw - 48}" height="3" rx="1.5" fill="{col}" opacity="0.88"/>'
            f'<circle cx="{tx + 38}" cy="57" r="20" fill="{col}" opacity="0.14"/>'
            + mini_icon(ikind, tx + 38, 57, col, 1.2)
            + f'<text x="{tx + 70}" y="57" font-family="{FONT_SANS}" font-size="26" font-weight="900" fill="{C["text"]}">{esc(val)}</text>'
            + f'<text x="{tx + 70}" y="76" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{col}">{lbl}</text>'
            + f'<path d="{sparkle_path(4.5, 1.0)}" transform="translate({tx + tw - 18},36)" fill="{col}">'
              f'<animate attributeName="opacity" values="0.25;1;0.25" dur="{2.5 + i * 0.45:.1f}s" repeatCount="indefinite"/>'
              f"</path>"
        )

    # Middle: Contribution Garden
    hx, hy, hw, hh = 22, 108, W - 44, 156
    b.append(
        f'<rect x="{hx}" y="{hy}" width="{hw}" height="{hh}" rx="14" fill="#0d0e20" stroke="{C["border"]}" stroke-width="1.2"/>'
        f'<text x="{hx + 18}" y="{hy + 22}" font-family="{FONT_SANS}" font-size="12.5" font-weight="800" letter-spacing="1.2" fill="{C["pink"]}">'
        f'✦  SAKURA CONTRIBUTION GARDEN</text>'
        f'<text x="{hx + 312}" y="{hy + 22}" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{C["mint"]}">'
        f'•  {stats["total_contributions"]} contributions in the last year</text>'
    )

    # Color ramp: midnight -> violet -> mauve -> sakura -> warm peach gold
    ramp = ["#191a32", "#3e2b6b", "#774db5", "#c87be8", "#f5a7d6", "#fab387"]
    lx = hx + hw - 166
    b.append(f'<text x="{lx}" y="{hy + 21}" font-family="{FONT_MONO}" font-size="9.5" fill="{C["muted"]}">LESS</text>')
    for ri, rc in enumerate(ramp):
        b.append(f'<rect x="{lx + 32 + ri * 14}" y="{hy + 12}" width="10" height="10" rx="2.5" fill="{rc}"/>')
    b.append(f'<text x="{lx + 122}" y="{hy + 21}" font-family="{FONT_MONO}" font-size="9.5" fill="{C["muted"]}">MORE</text>')

    weeks = stats.get("contrib_weeks", [])
    shown = weeks[-53:]
    cell, cgap = 13, 3.2
    grid_w = len(shown) * (cell + cgap) - cgap
    gx0 = hx + (hw - grid_w) / 2
    gy0 = hy + 38

    def col_for(cnt: int) -> str:
        if cnt <= 0:
            return ramp[0]
        if cnt == 1:
            return ramp[1]
        if cnt <= 3:
            return ramp[2]
        if cnt <= 6:
            return ramp[3]
        if cnt <= 10:
            return ramp[4]
        return ramp[5]

    tw_i = 0
    for wi, days in enumerate(shown):
        for di, cnt in enumerate(days[:7]):
            cx = gx0 + wi * (cell + cgap)
            cy = gy0 + di * (cell + cgap)
            col = col_for(cnt)
            if cnt >= 8:
                tw_i += 1
                dur = 2.0 + (tw_i % 5) * 0.45
                b.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="3" fill="{col}">'
                    f'<animate attributeName="opacity" values="0.72;1;0.72" dur="{dur:.2f}s" repeatCount="indefinite"/>'
                    f"</rect>"
                )
            else:
                b.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="3" fill="{col}"/>')

    # Gentle vertical sakura scanner beam across calendar
    b.append(
        f'<g clip-path="url(#calClip)">'
        f'<rect x="-60" y="{hy + 32}" width="64" height="118" fill="url(#scanBeam)">'
        f'<animate attributeName="x" values="-40;{W + 20}" dur="7.5s" repeatCount="indefinite"/>'
        f"</rect></g>"
    )

    # Bottom: Language Mastery Bar
    bx, by, bw, bh = 22, 278, W - 44, 64
    b.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="14" fill="#121329" stroke="{C["border"]}" stroke-width="1.2"/>')
    bar_x, bar_y, bar_w, bar_h = bx + 18, by + 15, bw - 36, 13
    b.append(f'<clipPath id="langBarClip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6.5"/></clipPath>')
    b.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6.5" fill="#1a1c38"/>')

    langs = stats.get("top_langs", [])
    cur_x = bar_x
    segs: list[str] = []
    for i, lg in enumerate(langs):
        seg_w = bar_w * lg["pct"] / 100.0
        if i == len(langs) - 1:
            seg_w = max(4.0, bar_x + bar_w - cur_x)
        segs.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{lg["color"]}"/>'
        )
        if cur_x > bar_x:
            segs.append(f'<rect x="{cur_x:.1f}" y="{bar_y}" width="1.6" height="{bar_h}" fill="#0d0e20"/>')
        cur_x += seg_w
    b.append(f'<g clip-path="url(#langBarClip)">{"".join(segs)}</g>')

    # Legend centered across bottom row
    lg_x = bx + 18
    lg_y = by + 46
    for lg in langs:
        name = lg["name"]
        label = f"{name} {lg['pct']:.1f}%"
        b.append(
            f'<circle cx="{lg_x + 4}" cy="{lg_y - 3.5}" r="4.2" fill="{lg["color"]}"/>'
            f'<text x="{lg_x + 13}" y="{lg_y}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{C["subtext"]}">{esc(label)}</text>'
        )
        lg_x += 18 + len(label) * 7.2 + 16

    return svg_doc(W, H, defs, "".join(b), "GitHub Anime Stats & Sakura Contribution Garden")


# ---------------------------------------------------------------------------
# 7. Ethereal Transparent Sakura Drift Divider
# ---------------------------------------------------------------------------
def make_sakura_stream() -> str:
    W, H = 960, 68
    defs = f"""
  <linearGradient id="windLine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0">
    <stop offset="0%" stop-color="{C["pink"]}" stop-opacity="0"/>
    <stop offset="30%" stop-color="{C["pink"]}" stop-opacity="0.55"/>
    <stop offset="55%" stop-color="{C["mauve"]}" stop-opacity="0.65"/>
    <stop offset="80%" stop-color="{C["cyan"]}" stop-opacity="0.45"/>
    <stop offset="100%" stop-color="{C["mauve"]}" stop-opacity="0"/>
  </linearGradient>
"""
    # Static scattered petals so frame 0 looks graceful immediately, plus drifting animated petals!
    static_petals = "".join([
        f'<path d="{petal_path(0.65)}" transform="translate({px},{py}) rotate({rot})" fill="{col}" opacity="0.78"/>'
        for px, py, rot, col in [
            (95, 28, 22, C["pink"]),
            (215, 42, -35, C["mauve"]),
            (360, 22, 48, C["sakura"]),
            (485, 36, -18, C["pink"]),
            (615, 24, 30, C["rose"]),
            (745, 40, -42, C["mauve"]),
            (865, 26, 15, C["pink"]),
        ]
    ])
    b = (
        f'<path d="M0,34 Q240,12 480,34 T960,34" fill="none" stroke="url(#windLine)" stroke-width="1.4" stroke-dasharray="14 10">'
        f'<animate attributeName="stroke-dashoffset" from="0" to="-96" dur="5.2s" repeatCount="indefinite"/>'
        f"</path>"
        f'<path d="M0,44 Q260,58 520,38 T960,44" fill="none" stroke="url(#windLine)" stroke-width="1.0" opacity="0.7" stroke-dasharray="10 14">'
        f'<animate attributeName="stroke-dashoffset" from="0" to="-96" dur="6.8s" repeatCount="indefinite"/>'
        f"</path>"
        + static_petals
        + f'<circle cx="290" cy="30" r="2.2" fill="{C["gold"]}" opacity="0.75"><animate attributeName="opacity" values="0.25;1;0.25" dur="2.8s" repeatCount="indefinite"/></circle>'
        + f'<circle cx="670" cy="36" r="2.2" fill="{C["cyan"]}" opacity="0.75"><animate attributeName="opacity" values="1;0.25;1" dur="3.1s" repeatCount="indefinite"/></circle>'
        + drifting_petals(14, W, H, seed=77, min_scale=0.48, max_scale=0.92, min_dur=5.5, max_dur=9.5, opacity=0.9)
        + fireflies(6, 80, W - 80, 26, 62, seed=88)
    )
    return svg_doc(W, H, defs, b, "Drifting Sakura Petals")


# ---------------------------------------------------------------------------
# 8. Footer — Lakeside Shrine, Sky Lanterns & Water Reflections
# ---------------------------------------------------------------------------
def make_footer(stats: dict) -> str:
    W, H = 960, 212
    login = stats.get("login", "hembramnishant50-glitch")
    defs = f"""
  <linearGradient id="fSky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#080915"/>
    <stop offset="52%" stop-color="#191336"/>
    <stop offset="82%" stop-color="#452354"/>
    <stop offset="100%" stop-color="#7c3e68"/>
  </linearGradient>
  <linearGradient id="fWater" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#2a1a42"/>
    <stop offset="100%" stop-color="#090a16"/>
  </linearGradient>
  <radialGradient id="lanternGlow" cx="50%" cy="48%" r="52%">
    <stop offset="0%" stop-color="#fff6d1"/>
    <stop offset="55%" stop-color="#fab387"/>
    <stop offset="100%" stop-color="#e36d70"/>
  </radialGradient>
  <linearGradient id="fBorder" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{C["mauve"]}" stop-opacity="0.72"/>
    <stop offset="50%" stop-color="{C["pink"]}" stop-opacity="0.88"/>
    <stop offset="100%" stop-color="{C["cyan"]}" stop-opacity="0.72"/>
  </linearGradient>
  <clipPath id="fClip"><rect x="0" y="0" width="{W}" height="{H}" rx="22"/></clipPath>
"""
    b: list[str] = ['<g clip-path="url(#fClip)">']
    b.append(f'<rect width="{W}" height="152" fill="url(#fSky)"/>')
    b.append(f'<rect y="152" width="{W}" height="{H - 152}" fill="url(#fWater)"/>')
    b.append(f'<line x1="0" y1="152" x2="{W}" y2="152" stroke="{C["pink"]}" stroke-width="1" opacity="0.28"/>')

    # Twinkling stars
    b.append(twinkling_stars(34, 24, W - 24, 14, 128, seed=91, avoid=(290, 42, 670, 138)))

    # Floating glowing sky lanterns (rising gently on left & right; softly visible on frame 0!)
    sky_lantern_positions = [
        (182, 112, 0.72), (242, 86, 0.56), (722, 102, 0.65),
        (782, 74, 0.50), (656, 122, 0.45), (298, 124, 0.44),
    ]
    for i, (lx, ly, sc) in enumerate(sky_lantern_positions):
        dur = 9.0 + i * 1.4
        begin = -i * 1.9
        b.append(
            f'<g opacity="0.82">'
            f'<circle cx="{lx}" cy="{ly}" r="{18*sc:.1f}" fill="{C["copper"]}" opacity="0.22"/>'
            f'<rect x="{lx - 6*sc:.1f}" y="{ly - 8*sc:.1f}" width="{12*sc:.1f}" height="{15*sc:.1f}" rx="{4*sc:.1f}" fill="url(#lanternGlow)"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0,12;{(8 if i % 2 == 0 else -8)},-58" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.15;0.92;0.88;0" keyTimes="0;0.15;0.82;1" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            f"</g>"
        )

    # Distant hill silhouettes
    b.append('<path d="M0,152 Q160,120 340,152 Q580,136 760,148 Q870,122 960,140 L960,152 Z" fill="#130f27"/>')

    # Right cozy Japanese lakeside shrine pavilion silhouette + warm amber window
    b.append(
        '<g transform="translate(812,92)">'
        '<path d="M-8,28 Q48,6 104,28 L94,35 Q48,18 2,35 Z" fill="#18122b"/>'
        '<rect x="12" y="32" width="72" height="30" fill="#130f24"/>'
        f'<rect x="34" y="39" width="28" height="16" rx="2" fill="{C["gold"]}" opacity="0.82">'
        f'<animate attributeName="opacity" values="0.68;0.95;0.68" dur="3.8s" repeatCount="indefinite"/>'
        f"</rect>"
        '<line x1="48" y1="39" x2="48" y2="55" stroke="#24192f" stroke-width="1.5"/>'
        '<line x1="34" y1="47" x2="62" y2="47" stroke="#24192f" stroke-width="1.2"/>'
        '</g>'
    )

    # Left sakura bough with two swaying hanging paper lanterns
    b.append(
        '<path d="M-12,48 C48,42 104,64 166,52" fill="none" stroke="#181026" stroke-width="7.5" stroke-linecap="round"/>'
        + sakura_flower(46, 40, 14, C["pink"], C["gold"], 0.92)
        + sakura_flower(86, 52, 16, C["sakura"], C["gold"], 0.94)
        + sakura_flower(128, 46, 13, "#ffe0f0", C["copper"], 0.90)
        + sakura_flower(160, 52, 11, C["mauve"], C["pink"], 0.88)
        + glowing_lantern(64, 52, scale=0.82, sway_dur=5.2, begin=0.0)
        + glowing_lantern(122, 54, scale=0.70, sway_dur=4.6, begin=1.1)
    )

    # Shimmering reflections in water
    water_ripples = [
        (56, 168, 42, C["copper"]), (108, 178, 36, C["gold"]), (62, 192, 28, C["pink"]),
        (420, 170, 120, C["mauve"]), (445, 186, 70, C["pink"]),
        (828, 166, 52, C["gold"]), (838, 182, 42, C["copper"]),
    ]
    for i, (wx, wy, ww, col) in enumerate(water_ripples):
        b.append(
            f'<line x1="{wx}" y1="{wy}" x2="{wx + ww}" y2="{wy}" stroke="{col}" stroke-width="2" stroke-linecap="round" opacity="0.28">'
            f'<animate attributeName="opacity" values="0.14;0.44;0.14" dur="{2.8 + i * 0.4:.1f}s" repeatCount="indefinite"/>'
            f"</line>"
        )

    # Drifting sakura petals
    b.append(drifting_petals(10, W, H, seed=64, min_scale=0.45, max_scale=0.85, min_dur=6.2, max_dur=10.5))

    # Center frosted sign-off pill
    b.append(
        f'<rect x="275" y="42" width="410" height="92" rx="20" fill="#101024" fill-opacity="0.72" stroke="{C["pink"]}" stroke-opacity="0.52" stroke-width="1.4"/>'
        + sakura_flower(305, 76, 10, C["pink"], C["gold"], 0.96)
        + sakura_flower(655, 76, 10, C["mauve"], C["gold"], 0.96)
        + f'<text x="480" y="70" text-anchor="middle" font-family="{FONT_JP}" font-size="13" font-weight="600" letter-spacing="4" fill="{C["pink"]}">またね</text>'
        + f'<text x="480" y="96" text-anchor="middle" font-family="{FONT_SANS}" font-size="20" font-weight="800" letter-spacing="2.2" fill="{C["text"]}">THANKS FOR VISITING</text>'
        + f'<text x="480" y="118" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{C["cyan"]}">github.com/{esc(login)}</text>'
    )

    # Bottom heart sparkle
    b.append(
        f'<g>{mini_icon("heart", 480, 180, C["coral"], 0.9)}'
        f'<animate attributeName="opacity" values="0.6;1;0.6" dur="2.1s" repeatCount="indefinite"/>'
        f"</g>"
    )

    # Outer border
    b.append(f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="21" fill="none" stroke="url(#fBorder)" stroke-width="2"/>')
    b.append("</g>")
    return svg_doc(W, H, defs, "".join(b), "Anime Footer — Thanks for Visiting")


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------
LANG_COLORS = {
    "Lua": C["sky"],
    "Shell": C["mint"],
    "CSS": C["pink"],
    "Less": C["lavender"],
    "Kotlin": C["mauve"],
    "Python": C["gold"],
    "TypeScript": C["cyan"],
    "QML": C["mint"],
}


def main() -> int:
    stats = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    ASSETS.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, str] = {
        "hero-banner.svg": make_hero(stats),
        "sakura-stream.svg": make_sakura_stream(),
        "divider-sheet.svg": make_divider("CHARACTER SHEET", "プロフィール", C["pink"]),
        "divider-loadout.svg": make_divider("LOADOUT & TECH", "装備と技術", C["cyan"]),
        "divider-quests.svg": make_divider("FEATURED QUESTS", "注目クエスト", C["gold"]),
        "divider-sidequests.svg": make_divider("SIDE QUESTS", "サイドクエスト", C["mauve"]),
        "divider-stats.svg": make_divider("ANIME STATS", "活動データ", C["mint"]),
        "player-card.svg": make_player_card(stats),
        "loadout.svg": make_loadout(),
        "stats-hud.svg": make_stats_hud(stats),
        "footer.svg": make_footer(stats),
    }

    feat_map = {r["name"]: r for r in stats.get("featured", [])}
    card_specs = [
        ("quest-coppernight.svg", "coppernight", "夜", "omarchy-coppernight-theme", "S-RANK", C["copper"], "Copper Night Theme", "OLED copper & mauve Omarchy rice"),
        ("quest-macchiato.svg", "macchiato", "珈琲", "omarchy-macchiato-core-theme", "A-RANK", C["mauve"], "Macchiato Core", "Solid-state Catppuccin Macchiato"),
        ("quest-lavender.svg", "lavender", "菫", "omarchy-lavender-theme", "A-RANK", C["pink"], "Lavender Theme", "Unified purple dark Omarchy rice"),
        ("quest-ronin.svg", "ronin", "浪", "omarchy-midnight-ronin", "B-RANK", C["coral"], "Midnight Ronin", "Dark late-night samurai rice"),
        ("quest-metaclean.svg", "metaclean", "盾", "MetaClean", "QUEST", C["mint"], "MetaClean", "Offline Android metadata stripper"),
        ("quest-eyecare.svg", "eyecare", "瞳", "omarchy-eyecare", "QUEST", C["cyan"], "Omarchy Eyecare", "20-20-20 Hyprland break manager"),
    ]

    for idx, (fname, ikey, jp_stamp, rname, rank, rcol, title, sub) in enumerate(card_specs):
        r = feat_map.get(rname, {})
        lang = r.get("lang") or "Config"
        lcol = LANG_COLORS.get(lang, C["lavender"])
        outputs[fname] = make_quest_card(
            icon_key=ikey,
            jp_stamp=jp_stamp,
            rank=rank,
            rank_col=rcol,
            title=title,
            subtitle=sub,
            lang=lang,
            lang_col=lcol,
            stars=int(r.get("stars", 0)),
            forks=int(r.get("forks", 0)),
            delay=idx * 0.75,
        )

    for name, svg in outputs.items():
        path = ASSETS / name
        path.write_text(svg, encoding="utf-8")
        print(f"Generated {path.relative_to(ROOT)} ({len(svg):,} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
