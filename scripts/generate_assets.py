#!/usr/bin/env python3
"""Generate animated Itachi Uchiha / Akatsuki-style SVGs for Nishant's GitHub profile.

Pure vector SVG + native SMIL animations (<animate>, <animateTransform>, <animateMotion>)
for crisp rendering and fluid motion directly on GitHub's README image proxy.
"""
from __future__ import annotations

import html
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "profile_stats.json"
ASSETS = ROOT / "assets"

# ---------------------------------------------------------------------------
# Palette: Itachi Uchiha / Akatsuki Blood-Moon Obsidian × Crimson
# ---------------------------------------------------------------------------
C = {
    "void": "#050307",
    "bg0": "#09060b",
    "bg1": "#110b12",
    "bg2": "#180f18",
    "slot": "#170e16",
    "border": "#3c1a24",
    "border_hi": "#d91c38",
    "crimson": "#dc143c",
    "scarlet": "#ff2442",
    "blood": "#8f0e23",
    "rose": "#ff6b7f",
    "ember": "#ff7a59",
    "gold": "#f5c489",
    "silver": "#d4cad2",
    "ash": "#9c8f99",
    "muted": "#82737d",
    "text": "#f7f0f2",
    "subtext": "#cbbec4",
    "white": "#fff5f7",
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


def akatsuki_cloud(cx: float, cy: float, sc: float = 1.0, opacity: float = 0.9) -> str:
    """Crisp iconic Akatsuki red cloud with thin white inner trim."""
    d = (
        "M-28,6 C-34,-2 -28,-12 -18,-10 C-15,-22 2,-24 9,-13 "
        "C18,-18 30,-10 28,2 C36,4 35,16 24,16 L-20,16 C-30,16 -33,10 -28,6 Z"
    )
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({sc:.2f})" opacity="{opacity:.2f}">'
        f'<path d="{d}" fill="{C["crimson"]}" stroke="{C["white"]}" stroke-width="2.0" stroke-linejoin="round"/>'
        f'<path d="M-16,4 C-16,-4 -6,-8 0,-2 C6,-6 16,-2 14,6" fill="none" stroke="{C["white"]}" stroke-width="1.3" stroke-linecap="round" opacity="0.88"/>'
        f"</g>"
    )


def mangekyo_emblem(cx: float, cy: float, r: float, spin_dur: float = 12.0, reverse: bool = False, opacity: float = 1.0) -> str:
    """Spinning Itachi 3-blade Mangekyō Sharingan crest."""
    blades = []
    for i in range(3):
        a = i * 120
        blades.append(
            f'<path d="M0,0 C{r * 0.28:.2f},{-r * 0.20:.2f} {r * 0.42:.2f},{-r * 0.58:.2f} 0,{-r * 0.94:.2f} '
            f'C{-r * 0.10:.2f},{-r * 0.55:.2f} {-r * 0.05:.2f},{-r * 0.28:.2f} 0,0 Z" '
            f'fill="#090306" transform="rotate({a})"/>'
        )
    rot_to = "-360" if reverse else "360"
    spin = (
        f'<animateTransform attributeName="transform" type="rotate" from="0" to="{rot_to}" '
        f'dur="{spin_dur:.1f}s" repeatCount="indefinite"/>'
        if spin_dur > 0
        else ""
    )
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f})" opacity="{opacity:.2f}">'
        f'<circle cx="0" cy="0" r="{r:.1f}" fill="{C["scarlet"]}" stroke="#0a0305" stroke-width="{max(1.2, r * 0.12):.1f}"/>'
        f"<g>{''.join(blades)}<circle cx=\"0\" cy=\"0\" r=\"{r * 0.34:.1f}\" fill=\"#090306\"/>{spin}</g>"
        f'<circle cx="0" cy="0" r="{r * 0.14:.1f}" fill="{C["scarlet"]}"/>'
        f"</g>"
    )


def feather_path(scale: float = 1.0) -> str:
    s = scale
    return f"M0,{-12*s:.1f} C{5*s:.1f},{-6*s:.1f} {4.5*s:.1f},{6*s:.1f} 0,{13*s:.1f} C{-4.5*s:.1f},{6*s:.1f} {-5*s:.1f},{-6*s:.1f} 0,{-12*s:.1f} Z"


def drifting_feathers(
    count: int,
    w: int,
    h: int,
    seed: int = 1,
    min_scale: float = 0.45,
    max_scale: float = 0.95,
    min_dur: float = 6.0,
    max_dur: float = 11.5,
    opacity: float = 0.9,
) -> str:
    rng = random.Random(seed)
    out: list[str] = []
    for i in range(count):
        x0 = rng.uniform(-20, w - 30)
        y0 = rng.uniform(-26, -8)
        dx1 = rng.uniform(30, 110)
        dx2 = rng.uniform(-25, 80)
        x3 = x0 + dx1 + dx2 + rng.uniform(25, 90)
        y3 = h + 28
        path = (
            f"M{x0:.1f},{y0:.1f} "
            f"C{x0 + dx1:.1f},{h * 0.32:.1f} "
            f"{x0 + dx1 + dx2:.1f},{h * 0.68:.1f} "
            f"{x3:.1f},{y3:.1f}"
        )
        sc = rng.uniform(min_scale, max_scale)
        dur = rng.uniform(min_dur, max_dur)
        begin = -rng.uniform(0, dur)
        rot_dur = rng.uniform(3.4, 6.4)
        rot_dir = 360 if i % 2 == 0 else -360
        edge = C["scarlet"] if i % 2 == 0 else C["crimson"]
        p = feather_path(sc)
        out.append(
            f'<g opacity="{opacity * 0.85:.2f}">'
            f'<animateMotion path="{path}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;{opacity:.2f};{opacity:.2f};0" '
            f'keyTimes="0;0.1;0.82;1" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<path d="{p}" fill="#0c0509" stroke="{edge}" stroke-width="0.8">'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="{rot_dir}" dur="{rot_dur:.2f}s" repeatCount="indefinite"/>'
            f"</path>"
            f"</g>"
        )
    return "".join(out)


def animated_crow(path: str, sc: float, dur: float, begin: float, tilt: float = -6.0) -> str:
    """Flying crow silhouette with flapping wings along a curved path."""
    return (
        f'<g opacity="0.92">'
        f'<animateMotion path="{path}" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<g transform="rotate({tilt:.1f}) scale({sc:.2f})">'
        f'<path fill="#080408">'
        f'<animate attributeName="d" values="'
        f'M-2,-1 Q-16,-20 -32,-26 Q-18,-2 -6,4 Z;'
        f'M-2,-1 Q-16,8 -30,16 Q-18,2 -6,4 Z;'
        f'M-2,-1 Q-16,-20 -32,-26 Q-18,-2 -6,4 Z" dur="0.58s" repeatCount="indefinite"/>'
        f"</path>"
        f'<path fill="#050205">'
        f'<animate attributeName="d" values="'
        f'M4,-1 Q14,-18 28,-24 Q18,-2 4,5 Z;'
        f'M4,-1 Q14,8 26,15 Q18,2 4,5 Z;'
        f'M4,-1 Q14,-18 28,-24 Q18,-2 4,5 Z" dur="0.58s" repeatCount="indefinite"/>'
        f"</path>"
        f'<path d="M-12,1 Q0,-5 12,0 L18,-2 L14,2 Q2,7 -10,5 L-22,9 L-18,3 L-23,1 Z" fill="#050205"/>'
        f'<circle cx="11" cy="-0.2" r="1.2" fill="{C["scarlet"]}"/>'
        f"</g></g>"
    )


def amaterasu_embers(count: int, x_min: int, x_max: int, y_min: int, y_max: int, seed: int = 7) -> str:
    rng = random.Random(seed)
    out: list[str] = []
    for i in range(count):
        cx = rng.uniform(x_min, x_max)
        cy = rng.uniform(y_min, y_max)
        r = rng.uniform(1.4, 2.8)
        col = (C["scarlet"], C["ember"], C["crimson"], C["rose"])[i % 4]
        dur = rng.uniform(3.2, 6.2)
        begin = -rng.uniform(0, dur)
        dy = rng.uniform(26, 56)
        dx = rng.uniform(-16, 16)
        out.append(
            f'<g opacity="0.7">'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 2.6:.1f}" fill="{C["crimson"]}" opacity="0.24"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{col}"/>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0,0;{dx:.1f},{-dy * 0.5:.1f};{-dx * 0.4:.1f},{-dy:.1f}" '
            f'dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.95;0.6;1;0" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f"</g>"
        )
    return "".join(out)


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


def vector_loadout_icon(key: str, cx: float, cy: float) -> str:
    t = f'transform="translate({cx:.1f},{cy:.1f})"'
    icons = {
        "ARCH": (
            f'<g {t}>'
            f'<path d="M0,-14 L4,-5 L11,11 Q4,7 0,7 Q-4,7 -11,11 L-4,-5 Z" fill="none" stroke="{C["rose"]}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M0,-14 C2,-7 6,2 10,10 C6,7 2,5 0,2 C-2,5 -6,7 -10,10 C-6,2 -2,-7 0,-14 Z" fill="{C["scarlet"]}" opacity="0.9"/>'
            f'<path d="M0,1 C2,4 3,6 3,9 L-3,9 C-3,6 -2,4 0,1 Z" fill="{C["bg2"]}"/>'
            f"</g>"
        ),
        "HYPRLAND": (
            f'<g {t}>'
            f'<rect x="-13" y="-12" width="12" height="24" rx="2.5" fill="{C["scarlet"]}" opacity="0.92"/>'
            f'<rect x="1.5" y="-12" width="11.5" height="11" rx="2.5" fill="{C["silver"]}" opacity="0.92"/>'
            f'<rect x="1.5" y="1.5" width="11.5" height="10.5" rx="2.5" fill="{C["blood"]}" opacity="0.95"/>'
            f'<circle cx="-7" cy="-6" r="1.4" fill="{C["void"]}"/>'
            f"</g>"
        ),
        "OMARCHY": mangekyo_emblem(cx, cy, 13.0, spin_dur=10.0),
        "NEOVIM": (
            f'<g {t}>'
            f'<path d="M-11,-11 L-5,-13 L-5,13 L-11,10 Z" fill="{C["silver"]}"/>'
            f'<path d="M5,-13 L11,-10 L11,11 L5,13 Z" fill="{C["scarlet"]}"/>'
            f'<path d="M-5,-13 L5,5 L5,13 L-5,-5 Z" fill="{C["crimson"]}"/>'
            f"</g>"
        ),
        "SHELL": (
            f'<g {t}>'
            f'<rect x="-13.5" y="-11.5" width="27" height="23" rx="4" fill="#0d070c" stroke="{C["crimson"]}" stroke-width="1.8"/>'
            f'<path d="M-8,-4 L-3,0 L-8,4" fill="none" stroke="{C["scarlet"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<line x1="0" y1="4.5" x2="7.5" y2="4.5" stroke="{C["gold"]}" stroke-width="2.4" stroke-linecap="round"/>'
            f"</g>"
        ),
        "KITTY": (
            f'<g {t}>'
            f'<path d="M-10,-4 L-11,-13 L-3,-8 Q0,-9 3,-8 L11,-13 L10,-4 C12,3 9,11 0,12 C-9,11 -12,3 -10,-4 Z" fill="#180e14" stroke="{C["crimson"]}" stroke-width="1.6"/>'
            f'<path d="M-8,-5 L-8.5,-10 L-4.5,-7 Z" fill="{C["scarlet"]}"/>'
            f'<path d="M8,-5 L8.5,-10 L4.5,-7 Z" fill="{C["scarlet"]}"/>'
            f'<circle cx="-4.2" cy="1" r="2.2" fill="{C["scarlet"]}"/>'
            f'<circle cx="4.2" cy="1" r="2.2" fill="{C["scarlet"]}"/>'
            f'<circle cx="-4.2" cy="1" r="0.8" fill="#090305"/>'
            f'<circle cx="4.2" cy="1" r="0.8" fill="#090305"/>'
            f"</g>"
        ),
        "TS": (
            f'<g {t}>'
            f'<rect x="-13" y="-13" width="26" height="26" rx="5" fill="#1f1018" stroke="{C["crimson"]}" stroke-width="1.8"/>'
            f'<text x="0" y="6.2" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" font-weight="900" fill="{C["white"]}">TS</text>'
            f"</g>"
        ),
        "QML": (
            f'<g {t}>'
            f'<polygon points="0,-13 11.5,-6.5 11.5,6.5 0,13 -11.5,6.5 -11.5,-6.5" fill="#1c0d14" stroke="{C["rose"]}" stroke-width="1.8"/>'
            f'<text x="0" y="4.2" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.8" font-weight="900" fill="{C["rose"]}">QML</text>'
            f"</g>"
        ),
        "KOTLIN": (
            f'<g {t}>'
            f'<path d="M-12,-12 L12,-12 L0,0 L12,12 L-12,12 Z" fill="url(#crimsonGrad)"/>'
            f"</g>"
        ),
        "PYTHON": (
            f'<g {t}>'
            f'<path d="M-1,-12 C-7,-12 -8,-9 -8,-5 L0,-5 L0,-3 L-11,-3 C-13,-3 -13,5 -8,6 L-5,6 L-5,1 C-5,-1 -3,-2 -1,-2 L5,-2 C7,-2 8,-4 8,-6 C8,-10 5,-12 -1,-12 Z" fill="{C["silver"]}"/>'
            f'<path d="M1,12 C7,12 8,9 8,5 L0,5 L0,3 L11,3 C13,3 13,-5 8,-6 L5,-6 L5,-1 C5,1 3,2 1,2 L-5,2 C-7,2 -8,4 -8,6 C-8,10 -5,12 1,12 Z" fill="{C["scarlet"]}"/>'
            f'<circle cx="-3.5" cy="-8.5" r="1.3" fill="{C["void"]}"/>'
            f'<circle cx="3.5" cy="8.5" r="1.3" fill="{C["void"]}"/>'
            f"</g>"
        ),
        "RUST": (
            f'<g {t}>'
            f'<circle cx="0" cy="0" r="9.5" fill="none" stroke="{C["ember"]}" stroke-width="3.0"/>'
            f'<circle cx="0" cy="0" r="12" fill="none" stroke="{C["gold"]}" stroke-width="2.2" stroke-dasharray="3.2 4.3"/>'
            f'<text x="0" y="4.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="900" fill="{C["text"]}">R</text>'
            f"</g>"
        ),
        "LUA": (
            f'<g {t}>'
            f'<circle cx="0" cy="1" r="10.5" fill="{C["blood"]}" stroke="{C["crimson"]}" stroke-width="1.2"/>'
            f'<circle cx="3.8" cy="-2.8" r="3.4" fill="{C["white"]}"/>'
            f'<circle cx="10.5" cy="-9.5" r="2.6" fill="{C["scarlet"]}"/>'
            f'<circle cx="0" cy="1" r="12.6" fill="none" stroke="{C["rose"]}" stroke-width="1" stroke-dasharray="2.5 3.2" opacity="0.72"/>'
            f"</g>"
        ),
    }
    return icons[key]


def quest_icon(key: str, cx: float, cy: float) -> str:
    t = f'transform="translate({cx:.1f},{cy:.1f})"'
    icons = {
        "coppernight": (
            f'<g {t}>'
            f'<path d="M5,-14 A14,14 0 1,0 14,7 A11,11 0 1,1 5,-14 Z" fill="{C["ember"]}"/>'
            f'<circle cx="7" cy="-6" r="2.4" fill="{C["gold"]}"/>'
            f"</g>"
        ),
        "macchiato": (
            f'<g {t}>'
            f'<path d="M-11,-3 L7,-3 L7,8 A7,7 0 0,1 0,15 L-4,15 A7,7 0 0,1 -11,8 Z" fill="{C["silver"]}"/>'
            f'<path d="M7,0 L11,0 A4,4 0 0,1 11,8 L7,8" fill="none" stroke="{C["rose"]}" stroke-width="2.4"/>'
            f'<line x1="-13" y1="17" x2="10" y2="17" stroke="{C["scarlet"]}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M-6,-8 Q-8,-12 -5,-15" fill="none" stroke="{C["scarlet"]}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path d="M0,-8 Q-2,-12 1,-15" fill="none" stroke="{C["gold"]}" stroke-width="1.8" stroke-linecap="round"/>'
            f"</g>"
        ),
        "lavender": mangekyo_emblem(cx, cy, 14.5, spin_dur=11.0),
        "ronin": (
            f'<g {t}>'
            f'<line x1="-12" y1="12" x2="13" y2="-13" stroke="{C["silver"]}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<line x1="-11" y1="11" x2="12" y2="-12" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round"/>'
            f'<line x1="-8" y1="2" x2="-2" y2="8" stroke="{C["gold"]}" stroke-width="3" stroke-linecap="round"/>'
            f'<line x1="-14" y1="14" x2="-6" y2="6" stroke="{C["crimson"]}" stroke-width="4.2" stroke-linecap="round"/>'
            f"</g>"
        ),
        "metaclean": (
            f'<g {t}>'
            f'<path d="M0,-15 L12,-10 L12,0 C12,8.5 6.5,13 0,16 C-6.5,13 -12,8.5 -12,0 L-12,-10 Z" fill="#1d0c13" stroke="{C["crimson"]}" stroke-width="2.2"/>'
            f'<path d="M-5,0 L-1.5,4 L6,-4" fill="none" stroke="{C["gold"]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
            f"</g>"
        ),
        "eyecare": mangekyo_emblem(cx, cy, 14.5, spin_dur=8.0, reverse=True),
    }
    return icons[key]


# ---------------------------------------------------------------------------
# 1. Hero Banner — Itachi Tsukuyomi Blood-Moon & Utility Pole Silhouette
# ---------------------------------------------------------------------------
def make_hero(stats: dict) -> str:
    W, H = 960, 360
    name = stats.get("name", "Nishant").upper()
    lv = stats.get("repos_count", 17)

    defs = f"""
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#050307"/>
    <stop offset="32%" stop-color="#18060d"/>
    <stop offset="68%" stop-color="#450b19"/>
    <stop offset="100%" stop-color="#8f1229"/>
  </linearGradient>
  <radialGradient id="bloodMoon" cx="50%" cy="46%" r="52%">
    <stop offset="0%" stop-color="#ff6675"/>
    <stop offset="52%" stop-color="#dc143c"/>
    <stop offset="100%" stop-color="#690617"/>
  </radialGradient>
  <radialGradient id="moonAura" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#ff1a3a" stop-opacity="0.48"/>
    <stop offset="52%" stop-color="#9e0921" stop-opacity="0.22"/>
    <stop offset="100%" stop-color="#050307" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="centerScrim" cx="50%" cy="48%" r="46%">
    <stop offset="0%" stop-color="#080308" stop-opacity="0.62"/>
    <stop offset="68%" stop-color="#080308" stop-opacity="0.25"/>
    <stop offset="100%" stop-color="#080308" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="titleGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#ffffff"/>
    <stop offset="55%" stop-color="#ffd9de"/>
    <stop offset="82%" stop-color="#ff4d63"/>
    <stop offset="100%" stop-color="#dc143c"/>
  </linearGradient>
  <linearGradient id="frameGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#ff2e4c" stop-opacity="0.92"/>
    <stop offset="50%" stop-color="#6e0b1e" stop-opacity="0.72"/>
    <stop offset="100%" stop-color="#ff5a6b" stop-opacity="0.88"/>
  </linearGradient>
  <linearGradient id="shimmerBar" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
    <stop offset="50%" stop-color="#ffcad2" stop-opacity="0.34"/>
    <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
  </linearGradient>
  <filter id="crimsonGlow" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="5.5" result="blur"/>
    <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="heroClip"><rect x="0" y="0" width="{W}" height="{H}" rx="22"/></clipPath>
  <clipPath id="badgeClip"><rect x="330" y="42" width="300" height="32" rx="16"/></clipPath>
"""

    b: list[str] = ['<g clip-path="url(#heroClip)">']
    b.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')

    # Giant Tsukuyomi Blood Moon behind center-right
    mx, my = 480, 178
    b.append(f'<circle cx="{mx}" cy="{my}" r="250" fill="url(#moonAura)"/>')
    b.append(f'<circle cx="{mx}" cy="{my}" r="142" fill="url(#bloodMoon)" opacity="0.90"/>')
    # Faint rotating Mangekyō watermark inside the blood moon!
    b.append(mangekyo_emblem(mx, my, 126, spin_dur=28.0, opacity=0.14))

    # Faint drifting Akatsuki red clouds (clear of perched silhouette & subtitle!)
    b.append(
        f'<g opacity="0.76">{akatsuki_cloud(150, 78, 1.08, 0.78)}{akatsuki_cloud(848, 62, 0.96, 0.76)}'
        f'<animateTransform attributeName="transform" type="translate" values="-12,0;12,0;-12,0" dur="18s" repeatCount="indefinite"/></g>'
    )
    b.append(
        f'<g opacity="0.48">{akatsuki_cloud(198, 206, 0.74, 0.62)}'
        f'<animateTransform attributeName="transform" type="translate" values="10,0;-10,0;10,0" dur="22s" repeatCount="indefinite"/></g>'
    )

    # Dark drifting cloud mist band across lower moon
    b.append(
        f'<g opacity="0.34">'
        f'<path d="M-40,248 Q160,218 360,240 Q560,218 760,244 Q900,224 1020,246 L1020,276 L-40,276 Z" fill="#14040a"/>'
        f'<animateTransform attributeName="transform" type="translate" values="-20,0;20,0;-20,0" dur="20s" repeatCount="indefinite"/>'
        f"</g>"
    )

    # Distant village & mountain silhouettes
    b.append(
        '<path d="M0,282 Q130,238 270,272 Q420,240 580,274 Q740,228 960,264 L960,360 L0,360 Z" fill="#110509"/>'
        '<path d="M0,308 Q220,282 440,304 Q680,278 960,302 L960,360 L0,360 Z" fill="#080306"/>'
    )

    # Iconic Electric Utility Pole + Power Lines + Perched Itachi Silhouette (RIGHT side!)
    px, py = 808, 128
    b.append(
        # Power lines curving off-frame
        f'<path d="M{px - 60},{py + 22} Q620,218 390,264" fill="none" stroke="#0b0408" stroke-width="1.6"/>'
        f'<path d="M{px + 54},{py + 22} Q900,192 980,214" fill="none" stroke="#0b0408" stroke-width="1.5"/>'
        f'<path d="M{px - 44},{py + 46} Q630,238 400,280" fill="none" stroke="#0b0408" stroke-width="1.2"/>'
        # Vertical pole + crossbars
        f'<rect x="{px - 4}" y="{py + 12}" width="8" height="230" fill="#090307"/>'
        f'<rect x="{px - 62}" y="{py + 20}" width="124" height="6" rx="1.5" fill="#090307"/>'
        f'<rect x="{px - 46}" y="{py + 44}" width="92" height="5" rx="1.2" fill="#090307"/>'
        # Subtle insulators
        f'<rect x="{px - 56}" y="{py + 15}" width="4" height="7" fill="#14070d"/>'
        f'<rect x="{px + 52}" y="{py + 15}" width="4" height="7" fill="#14070d"/>'
        # Perched Itachi cloak silhouette atop the pole!
        f'<g transform="translate({px},{py + 12})">'
        f'<path d="M-14,0 C-18,-18 -14,-36 -4,-44 C0,-48 6,-46 10,-42 C18,-32 16,-14 14,0 Z" fill="#050205"/>'
        # Fluttering cloak tail
        f'<path fill="#050205">'
        f'<animate attributeName="d" values="'
        f'M-12,-24 L-38,-6 L-28,6 L-8,-2 Z;'
        f'M-12,-24 L-44,-14 L-30,0 L-8,-2 Z;'
        f'M-12,-24 L-38,-6 L-28,6 L-8,-2 Z" dur="2.8s" repeatCount="indefinite"/>'
        f"</path>"
        # High collar & head
        f'<circle cx="2" cy="-50" r="8.2" fill="#050205"/>'
        # Piercing glowing Sharingan eye glint!
        f'<circle cx="-1" cy="-50" r="1.8" fill="{C["scarlet"]}">'
        f'<animate attributeName="opacity" values="0.5;1;0.5" dur="2.2s" repeatCount="indefinite"/>'
        f"</circle>"
        # Subtle red Akatsuki cloud glow peek on silhouette
        f'<circle cx="-4" cy="-18" r="2.2" fill="{C["crimson"]}" opacity="0.65"/>'
        f"</g>"
    )

    # Left foreground traditional dark torii silhouette framing
    b.append(
        '<g transform="translate(52,226)" opacity="0.88">'
        '<rect x="14" y="16" width="8" height="86" fill="#090307"/>'
        '<rect x="64" y="16" width="8" height="86" fill="#090307"/>'
        '<rect x="4" y="30" width="78" height="6" fill="#090307"/>'
        '<path d="M-8,8 Q43,16 94,8 L90,18 Q43,23 -4,18 Z" fill="#090307"/>'
        '<line x1="-6" y1="8" x2="92" y2="8" stroke="#dc143c" stroke-width="1.2" opacity="0.55"/>'
        '</g>'
    )

    # Animated Uchiha crows swooping across the blood moon!
    b.append(animated_crow("M-40,145 Q280,82 580,152 T1020,108", 0.72, 11.5, -1.5, -8))
    b.append(animated_crow("M1010,224 Q680,168 420,210 T-50,152", 0.90, 9.8, -4.2, 6))
    b.append(animated_crow("M-50,92 Q320,138 660,72 T1020,126", 0.50, 14.0, -7.0, -5))

    # Center atmospheric scrim so white/crimson title pops sharply
    b.append(f'<ellipse cx="480" cy="176" rx="330" ry="125" fill="url(#centerScrim)"/>')

    # Falling crimson feathers & rising embers
    b.append(drifting_feathers(14, W, H, seed=27, min_scale=0.5, max_scale=1.0, min_dur=6.0, max_dur=11.0))
    b.append(amaterasu_embers(14, 30, W - 30, 250, 355, seed=19))

    # --- CENTER ITACHI / NISHANT TITLE OVERLAY ---
    b.append(
        f'<rect x="330" y="42" width="300" height="32" rx="16" fill="#12070e" fill-opacity="0.86" stroke="{C["crimson"]}" stroke-opacity="0.78" stroke-width="1.3"/>'
        f'<g clip-path="url(#badgeClip)">'
        f'<rect x="240" y="42" width="90" height="32" fill="url(#shimmerBar)" transform="skewX(-20)">'
        f'<animate attributeName="x" values="240;720;720" keyTimes="0;0.45;1" dur="5.6s" repeatCount="indefinite"/>'
        f"</rect></g>"
        + mangekyo_emblem(352, 58, 9.0, spin_dur=9.0)
        + f'<text x="488" y="62.5" text-anchor="middle" font-family="{FONT_JP}" font-size="11.5" font-weight="700" letter-spacing="2.2" fill="{C["gold"]}">'
          f'暁  •  PLAYER 01  •  LV.{lv}</text>'
    )

    # Japanese subtitle
    b.append(
        f'<text x="480" y="106" text-anchor="middle" font-family="{FONT_JP}" font-size="14.5" font-weight="700" letter-spacing="10" fill="{C["rose"]}" opacity="0.92">'
        f'ニシャント  •  月読</text>'
    )

    # Bold glowing title
    b.append(
        f'<text x="480" y="182" text-anchor="middle" font-family="{FONT_SANS}" font-size="82" font-weight="900" letter-spacing="12" '
        f'fill="#120308" opacity="0.65" transform="translate(0,4)">{esc(name)}</text>'
        f'<text x="480" y="182" text-anchor="middle" font-family="{FONT_SANS}" font-size="82" font-weight="900" letter-spacing="12" '
        f'fill="url(#titleGrad)" filter="url(#crimsonGlow)">{esc(name)}</text>'
    )

    # Subtitle line + scarlet cursor
    b.append(
        f'<text x="480" y="218" text-anchor="middle" font-family="{FONT_SANS}" font-size="15.5" font-weight="700" letter-spacing="3.6" fill="{C["silver"]}">'
        f'STUDENT  ✦  LINUX RICER  ✦  OMARCHY BUILDER</text>'
        f'<rect x="752" y="205" width="3" height="16" rx="1.5" fill="{C["scarlet"]}">'
        f'<animate attributeName="opacity" values="1;1;0;0" dur="1.1s" repeatCount="indefinite"/>'
        f"</rect>"
    )

    # Minimal obsidian pills
    pills = [
        ("Arch Linux", C["crimson"]),
        ("Hyprland", C["scarlet"]),
        ("Omarchy", C["gold"]),
        ("Open Source", C["rose"]),
    ]
    pw, pgap = 122, 12
    px0 = (W - (len(pills) * pw + (len(pills) - 1) * pgap)) // 2
    for i, (label, col) in enumerate(pills):
        bx = px0 + i * (pw + pgap)
        b.append(
            f'<rect x="{bx}" y="248" width="{pw}" height="28" rx="14" fill="#10060c" fill-opacity="0.86" stroke="{col}" stroke-opacity="0.68" stroke-width="1.2"/>'
            f'<circle cx="{bx + 15}" cy="262" r="3" fill="{col}">'
            f'<animate attributeName="opacity" values="0.45;1;0.45" dur="{2.2 + i * 0.4:.1f}s" repeatCount="indefinite"/>'
            f"</circle>"
            f'<text x="{bx + pw / 2 + 5}" y="266" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" letter-spacing="0.6" fill="{C["text"]}">{esc(label)}</text>'
        )

    # Outer frame & crisp crimson corner brackets
    b.append(
        f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="21" fill="none" stroke="url(#frameGrad)" stroke-width="2.4"/>'
        f'<rect x="9" y="9" width="{W - 18}" height="{H - 18}" rx="15" fill="none" stroke="{C["crimson"]}" stroke-opacity="0.22" stroke-width="1"/>'
    )
    for (cx, cy, sx, sy) in [(22, 22, 1, 1), (W - 22, 22, -1, 1), (22, H - 22, 1, -1), (W - 22, H - 22, -1, -1)]:
        b.append(
            f'<path d="M{cx},{cy + 14*sy} L{cx},{cy} L{cx + 14*sx},{cy}" fill="none" stroke="{C["scarlet"]}" stroke-width="2" stroke-linecap="round" opacity="0.8"/>'
        )

    b.append("</g>")
    return svg_doc(W, H, defs, "".join(b), f"{name} — Itachi Uchiha Blood Moon Banner")


# ---------------------------------------------------------------------------
# 2. Chapter Ribbons — Spinning Mangekyō Sharingan Dividers
# ---------------------------------------------------------------------------
def make_divider(title: str, jp: str, accent: str) -> str:
    W, H = 960, 52
    defs = f"""
  <linearGradient id="divLine" gradientUnits="userSpaceOnUse" x1="20" y1="0" x2="{W - 20}" y2="0">
    <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
    <stop offset="22%" stop-color="{C["crimson"]}" stop-opacity="0.72"/>
    <stop offset="50%" stop-color="{C["scarlet"]}" stop-opacity="0.95"/>
    <stop offset="78%" stop-color="{C["crimson"]}" stop-opacity="0.72"/>
    <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="plateBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#190d14"/>
    <stop offset="100%" stop-color="#0d060b"/>
  </linearGradient>
"""
    pw = max(280, len(title) * 12 + 124)
    px = (W - pw) // 2
    cy = H // 2
    b = (
        f'<rect x="20" y="{cy - 1}" width="{W - 40}" height="2" rx="1" fill="url(#divLine)"/>'
        f'<g>'
        f'<circle cx="0" cy="0" r="6" fill="{C["scarlet"]}" opacity="0.32"/>'
        f'<circle cx="0" cy="0" r="2.6" fill="{C["white"]}"/>'
        f'<animateMotion path="M40,{cy} L{W - 40},{cy}" dur="5.8s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="5.8s" repeatCount="indefinite"/>'
        f"</g>"
        f'<rect x="{px}" y="6" width="{pw}" height="40" rx="20" fill="url(#plateBg)" stroke="{accent}" stroke-width="1.6" stroke-opacity="0.88"/>'
        + mangekyo_emblem(px + 25, cy, 9.5, spin_dur=10.0)
        + mangekyo_emblem(px + pw - 25, cy, 9.5, spin_dur=10.0, reverse=True)
        + f'<text x="{W/2}" y="22" text-anchor="middle" font-family="{FONT_JP}" font-size="9.5" font-weight="700" letter-spacing="3.2" fill="{accent}" opacity="0.92">{esc(jp)}</text>'
        + f'<text x="{W/2}" y="38.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" font-weight="800" letter-spacing="3.2" fill="{C["text"]}">{esc(title)}</text>'
    )
    return svg_doc(W, H, defs, b, title)


# ---------------------------------------------------------------------------
# 3. Character Status Card (paired alongside assets/itachi-pfp.gif in README!)
# ---------------------------------------------------------------------------
def make_player_card(stats: dict) -> str:
    W, H = 684, 260
    name = stats.get("name", "Nishant").upper()
    stars = stats.get("total_stars", 0)
    commits = stats.get("total_commits", 0)
    contribs = stats.get("total_contributions", 0)
    rank = "S-RANK" if stars >= 100 else "A-RANK"

    defs = f"""
  <linearGradient id="cardBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#150b11"/>
    <stop offset="60%" stop-color="#0f080d"/>
    <stop offset="100%" stop-color="#1a0911"/>
  </linearGradient>
  <linearGradient id="cardBorder" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{C["scarlet"]}" stop-opacity="0.9"/>
    <stop offset="50%" stop-color="{C["blood"]}" stop-opacity="0.7"/>
    <stop offset="100%" stop-color="{C["rose"]}" stop-opacity="0.8"/>
  </linearGradient>
  <linearGradient id="hpGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{C["blood"]}"/>
    <stop offset="100%" stop-color="{C["scarlet"]}"/>
  </linearGradient>
  <linearGradient id="mpGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#8b7d8a"/>
    <stop offset="100%" stop-color="{C["white"]}"/>
  </linearGradient>
  <linearGradient id="xpGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{C["crimson"]}"/>
    <stop offset="100%" stop-color="{C["gold"]}"/>
  </linearGradient>
  <linearGradient id="barShine" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
    <stop offset="50%" stop-color="#ffe5e9" stop-opacity="0.48"/>
    <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="pcClip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20"/></clipPath>
"""
    b: list[str] = ['<g clip-path="url(#pcClip)">']
    b.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20" fill="url(#cardBg)"/>')
    b.append(f'<circle cx="{W - 60}" cy="40" r="130" fill="{C["crimson"]}" opacity="0.09"/>')
    b.append(
        f'<text x="{W - 22}" y="226" text-anchor="end" font-family="{FONT_JP}" font-size="112" font-weight="900" fill="{C["crimson"]}" opacity="0.07">暁</text>'
    )

    rx, rw = 26, W - 52
    # Header
    b.append(
        f'<text x="{rx}" y="38" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="2" fill="{C["rose"]}">SHINOBI PROFILE  •  暁 AKATSUKI</text>'
        f'<text x="{rx}" y="74" font-family="{FONT_SANS}" font-size="34" font-weight="900" letter-spacing="2.5" fill="{C["text"]}">{esc(name)}</text>'
        f'<text x="{rx + len(name) * 24 + 20}" y="71" font-family="{FONT_JP}" font-size="13.5" font-weight="700" letter-spacing="4" fill="{C["scarlet"]}">ニシャント</text>'
    )

    # S-RANK badge with spinning mini Mangekyō
    bx = W - 168
    b.append(
        f'<rect x="{bx}" y="30" width="142" height="40" rx="12" fill="#210a12" stroke="{C["crimson"]}" stroke-width="1.6"/>'
        + mangekyo_emblem(bx + 24, 50, 10.5, spin_dur=9.0)
        + f'<text x="{bx + 86}" y="55" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" font-weight="900" letter-spacing="1.6" fill="{C["gold"]}">{rank}</text>'
    )

    # Chips
    chips = [
        ("CLASS", "Student · Linux Ricer", C["scarlet"], 206),
        ("CLAN", "Uchiha · Omarchy", C["gold"], 186),
        ("OS", "Arch Linux", C["silver"], 124),
    ]
    cx = rx
    for tag, val, col, cw in chips:
        b.append(
            f'<rect x="{cx}" y="88" width="{cw}" height="26" rx="8" fill="{C["slot"]}" stroke="{col}" stroke-opacity="0.48" stroke-width="1"/>'
            f'<text x="{cx + 10}" y="105" font-family="{FONT_MONO}" font-size="9.2" font-weight="800" fill="{col}">{tag}</text>'
            f'<text x="{cx + (48 if tag != "OS" else 30)}" y="105" font-family="{FONT_SANS}" font-size="11.2" font-weight="600" fill="{C["text"]}">{esc(val)}</text>'
        )
        cx += cw + 10

    def liquid_bar(y: int, tag: str, label: str, val_text: str, ratio: float, grad_id: str, accent: str, icon_kind: str, delay: float) -> str:
        bx0 = rx + 114
        bw = 420
        bh = 15
        fill_w = max(28, min(bw, round(bw * ratio)))
        cid = f"bar_{tag}"
        return (
            mini_icon(icon_kind, rx + 9, y + 7.5, accent, 0.90)
            + f'<text x="{rx + 25}" y="{y + 12}" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" fill="{accent}">{tag}</text>'
            + f'<text x="{rx + 53}" y="{y + 11.5}" font-family="{FONT_SANS}" font-size="10.5" font-weight="600" fill="{C["muted"]}">{label}</text>'
            + f'<rect x="{bx0}" y="{y}" width="{bw}" height="{bh}" rx="7.5" fill="#090408" stroke="{C["border"]}" stroke-width="1"/>'
            + f'<clipPath id="{cid}"><rect x="{bx0 + 1}" y="{y + 1}" width="{fill_w - 2}" height="{bh - 2}" rx="6.5"/></clipPath>'
            + f'<rect x="{bx0 + 1}" y="{y + 1}" width="{fill_w - 2}" height="{bh - 2}" rx="6.5" fill="url(#{grad_id})">'
              f'<animate attributeName="width" from="0" to="{fill_w - 2}" dur="1.1s" begin="{delay:.2f}s" fill="freeze"/>'
              f"</rect>"
            + f'<g clip-path="url(#{cid})">'
              f'<rect x="{bx0 - 90}" y="{y}" width="80" height="{bh}" fill="url(#barShine)" transform="skewX(-18)">'
              f'<animate attributeName="x" values="{bx0 - 90};{bx0 + bw + 40};{bx0 + bw + 40}" keyTimes="0;0.5;1" dur="4.2s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
              f"</rect></g>"
            + f'<text x="{bx0 + bw + 14}" y="{y + 12}" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{C["text"]}">{esc(val_text)}</text>'
        )

    b.append(liquid_bar(129, "HP", "STARS", f"{stars} ★", min(1.0, stars / 250), "hpGrad", C["scarlet"], "heart", 0.0))
    b.append(liquid_bar(154, "MP", "COMMITS", f"{commits}", min(1.0, commits / 750), "mpGrad", C["silver"], "bolt", 0.15))
    b.append(liquid_bar(179, "XP", "CONTRIB", f"{contribs}", min(1.0, contribs / 800), "xpGrad", C["gold"], "star", 0.30))

    # Quote box
    dy = 207
    b.append(
        f'<rect x="{rx}" y="{dy}" width="{rw}" height="38" rx="10" fill="#0b0509" fill-opacity="0.92" stroke="{C["border"]}" stroke-width="1.2"/>'
        f'<rect x="{rx}" y="{dy + 6}" width="4" height="26" rx="2" fill="{C["scarlet"]}"/>'
        f'<text x="{rx + 18}" y="{dy + 24}" font-family="{FONT_SANS}" font-size="12.6" font-style="italic" font-weight="500" fill="{C["gold"]}">'
        f'“Those who cannot acknowledge themselves will eventually fail.”</text>'
        f'<text x="{rx + rw - 20}" y="{dy + 24}" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" fill="{C["scarlet"]}">▼'
        f'<animate attributeName="opacity" values="1;0.25;1" dur="1.15s" repeatCount="indefinite"/>'
        f'<animateTransform attributeName="transform" type="translate" values="0,0;0,3;0,0" dur="1.15s" repeatCount="indefinite"/>'
        f"</text>"
    )

    b.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20" fill="none" stroke="url(#cardBorder)" stroke-width="2"/>')
    b.append("</g>")
    return svg_doc(W, H, defs, "".join(b), "Itachi Style Shinobi Character Sheet")


# ---------------------------------------------------------------------------
# 4. Loadout & Tech Inventory
# ---------------------------------------------------------------------------
def make_loadout() -> str:
    W, H = 960, 236
    defs = f"""
  <linearGradient id="deckBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#140b11"/>
    <stop offset="100%" stop-color="#0b060a"/>
  </linearGradient>
  <linearGradient id="deckBorder" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{C["crimson"]}" stop-opacity="0.88"/>
    <stop offset="50%" stop-color="{C["blood"]}" stop-opacity="0.68"/>
    <stop offset="100%" stop-color="{C["rose"]}" stop-opacity="0.82"/>
  </linearGradient>
  <linearGradient id="crimsonGrad" x1="0" y1="1" x2="1" y2="0">
    <stop offset="0%" stop-color="#6b0719"/>
    <stop offset="55%" stop-color="#dc143c"/>
    <stop offset="100%" stop-color="#ff7a59"/>
  </linearGradient>
"""
    b: list[str] = [
        f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20" fill="url(#deckBg)" stroke="url(#deckBorder)" stroke-width="2"/>'
    ]
    rows = [
        ("DAILY", "RIG", "日常装備", C["scarlet"], [
            ("ARCH", "Arch Linux", C["crimson"]),
            ("HYPRLAND", "Hyprland", C["scarlet"]),
            ("OMARCHY", "Omarchy", C["rose"]),
            ("NEOVIM", "Neovim", C["silver"]),
            ("SHELL", "Shell", C["gold"]),
            ("KITTY", "Kitty", C["ember"]),
        ]),
        ("TECH", "STACK", "開発忍術", C["gold"], [
            ("TS", "TypeScript", C["silver"]),
            ("QML", "QML", C["rose"]),
            ("KOTLIN", "Kotlin", C["crimson"]),
            ("PYTHON", "Python", C["gold"]),
            ("RUST", "Rust", C["ember"]),
            ("LUA", "Lua", C["scarlet"]),
        ]),
    ]

    sw, sh, gap, sx0 = 128, 92, 11, 114
    for r_idx, (t1, t2, jp, rcol, items) in enumerate(rows):
        ry = 20 + r_idx * 104
        b.append(
            f'<rect x="18" y="{ry}" width="84" height="{sh}" rx="14" fill="#180d14" stroke="{rcol}" stroke-opacity="0.62" stroke-width="1.4"/>'
            f'<text x="60" y="{ry + 30}" text-anchor="middle" font-family="{FONT_JP}" font-size="9" font-weight="700" letter-spacing="1.2" fill="{rcol}" opacity="0.9">{jp}</text>'
            f'<text x="60" y="{ry + 50}" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="800" letter-spacing="1.5" fill="{C["text"]}">{t1}</text>'
            f'<text x="60" y="{ry + 67}" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="800" letter-spacing="1.5" fill="{rcol}">{t2}</text>'
        )
        for i, (ikey, label, col) in enumerate(items):
            sx = sx0 + i * (sw + gap)
            delay = r_idx * 0.5 + i * 0.25
            b.append(
                f'<rect x="{sx}" y="{ry}" width="{sw}" height="{sh}" rx="14" fill="{C["slot"]}" stroke="{col}" stroke-opacity="0.34" stroke-width="1.2"/>'
                f'<rect x="{sx + 22}" y="{ry}" width="{sw - 44}" height="3" rx="1.5" fill="{col}" opacity="0.88">'
                f'<animate attributeName="opacity" values="0.38;1;0.38" dur="3.4s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
                f"</rect>"
                f'<circle cx="{sx + sw / 2}" cy="{ry + 37}" r="22" fill="{col}" opacity="0.11">'
                f'<animate attributeName="r" values="21;23.5;21" dur="3.6s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
                f"</circle>"
                f'<g><animateTransform attributeName="transform" type="translate" values="0,0;0,-2.5;0,0" dur="3.2s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
                + vector_loadout_icon(ikey, sx + sw / 2, ry + 37)
                + f'</g>'
                f'<text x="{sx + sw / 2}" y="{ry + 76}" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" letter-spacing="0.4" fill="{C["text"]}">{esc(label)}</text>'
            )

    return svg_doc(W, H, defs, "".join(b), "Itachi Style Loadout & Tech")


# ---------------------------------------------------------------------------
# 5. Featured Quest Cards — S-Rank Akatsuki Bounty Cards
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
    <stop offset="0%" stop-color="#170c13"/>
    <stop offset="100%" stop-color="#0d060b"/>
  </linearGradient>
  <radialGradient id="{gid}_aura" cx="16%" cy="50%" r="55%">
    <stop offset="0%" stop-color="{rank_col}" stop-opacity="0.24"/>
    <stop offset="100%" stop-color="{rank_col}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="{gid}_sheen" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#ff2e4c" stop-opacity="0"/>
    <stop offset="50%" stop-color="#ffdfe5" stop-opacity="0.16"/>
    <stop offset="100%" stop-color="#ff2e4c" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="{gid}_clip"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18"/></clipPath>
"""
    b: list[str] = [f'<g clip-path="url(#{gid}_clip)">']
    b.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="url(#{gid}_bg)"/>')
    b.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="url(#{gid}_aura)"/>')
    b.append(f'<rect x="24" y="2" width="120" height="3" rx="1.5" fill="{rank_col}" opacity="0.92"/>')
    b.append(
        f'<text x="{W - 18}" y="{H - 22}" text-anchor="end" font-family="{FONT_JP}" font-size="88" font-weight="900" fill="{rank_col}" opacity="0.07">{esc(jp_stamp)}</text>'
    )

    ex, ey = 58, 73
    b.append(
        f'<circle cx="{ex}" cy="{ey}" r="36" fill="#0d050a" stroke="{rank_col}" stroke-opacity="0.58" stroke-width="1.6"/>'
        f'<circle cx="{ex}" cy="{ey}" r="40" fill="none" stroke="{rank_col}" stroke-opacity="0.34" stroke-width="1.2" stroke-dasharray="6 8">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {ex} {ey}" to="360 {ex} {ey}" dur="16s" repeatCount="indefinite"/>'
        f"</circle>"
        + quest_icon(icon_key, ex, ey)
    )

    tx = 116
    b.append(
        f'<rect x="{tx}" y="22" width="76" height="22" rx="11" fill="{rank_col}"/>'
        f'<text x="{tx + 38}" y="37" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.2" font-weight="800" fill="{C["void"]}">{esc(rank)}</text>'
    )
    star_str = f"{stars}"
    spw = max(56, 36 + len(star_str) * 8)
    b.append(
        f'<rect x="{W - 22 - spw}" y="22" width="{spw}" height="22" rx="11" fill="#210d15" stroke="{C["gold"]}" stroke-opacity="0.45" stroke-width="1"/>'
        + mini_icon("star", W - 22 - spw + 15, 33, C["gold"], 0.72)
        + f'<text x="{W - 22 - spw + 27}" y="37" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{C["gold"]}">{star_str}</text>'
    )
    b.append(
        f'<text x="{tx}" y="70" font-family="{FONT_SANS}" font-size="19" font-weight="800" letter-spacing="0.4" fill="{C["text"]}">{esc(title)}</text>'
        f'<text x="{tx}" y="92" font-family="{FONT_SANS}" font-size="11.8" font-weight="500" fill="{C["subtext"]}">{esc(subtitle)}</text>'
        f'<line x1="{tx}" y1="106" x2="{W - 22}" y2="106" stroke="{C["border"]}" stroke-opacity="0.72" stroke-width="1"/>'
        f'<circle cx="{tx + 6}" cy="122" r="4.2" fill="{lang_col}"/>'
        f'<text x="{tx + 17}" y="126" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{lang_col}">{esc(lang)}</text>'
        f'<text x="{W - 22}" y="126" text-anchor="end" font-family="{FONT_MONO}" font-size="10.8" font-weight="600" fill="{C["muted"]}">{esc(extra)}</text>'
    )
    b.append(
        f'<rect x="-140" y="0" width="95" height="{H}" fill="url(#{gid}_sheen)" transform="skewX(-22)">'
        f'<animate attributeName="x" values="-140;600;600" keyTimes="0;0.34;1" dur="7.2s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
        f"</rect>"
    )
    b.append(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="18" fill="none" stroke="{rank_col}" stroke-opacity="0.7" stroke-width="1.6"/>')
    b.append("</g>")
    return svg_doc(W, H, defs, "".join(b), f"Quest: {title}")


# ---------------------------------------------------------------------------
# 6. Stats HUD — Tsukuyomi Blood-Moon Contribution Grid
# ---------------------------------------------------------------------------
def make_stats_hud(stats: dict) -> str:
    W, H = 960, 362
    defs = f"""
  <linearGradient id="hudBg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#140b11"/>
    <stop offset="100%" stop-color="#0b060a"/>
  </linearGradient>
  <linearGradient id="hudBorder" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{C["crimson"]}" stop-opacity="0.82"/>
    <stop offset="50%" stop-color="{C["blood"]}" stop-opacity="0.68"/>
    <stop offset="100%" stop-color="{C["ember"]}" stop-opacity="0.78"/>
  </linearGradient>
  <linearGradient id="scanBeam" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{C["scarlet"]}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{C["scarlet"]}" stop-opacity="0.20"/>
    <stop offset="100%" stop-color="{C["scarlet"]}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="calClip"><rect x="34" y="140" width="892" height="114" rx="8"/></clipPath>
"""
    b: list[str] = [
        f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20" fill="url(#hudBg)" stroke="url(#hudBorder)" stroke-width="2"/>'
    ]
    tiles = [
        ("TOTAL STARS", str(stats["total_stars"]), C["gold"], "star"),
        ("COMMITS", str(stats["total_commits"]), C["scarlet"], "bolt"),
        ("PUBLIC REPOS", str(stats["repos_count"]), C["rose"], "repo"),
        ("FOLLOWERS", str(stats["followers"]), C["silver"], "users"),
    ]
    tw, gap = 220, 12
    for i, (lbl, val, col, ikind) in enumerate(tiles):
        tx = 22 + i * (tw + gap)
        b.append(
            f'<rect x="{tx}" y="20" width="{tw}" height="74" rx="14" fill="{C["slot"]}" stroke="{col}" stroke-opacity="0.52" stroke-width="1.3"/>'
            f'<rect x="{tx + 24}" y="20" width="{tw - 48}" height="3" rx="1.5" fill="{col}" opacity="0.9"/>'
            f'<circle cx="{tx + 38}" cy="57" r="20" fill="{col}" opacity="0.14"/>'
            + mini_icon(ikind, tx + 38, 57, col, 1.2)
            + f'<text x="{tx + 70}" y="57" font-family="{FONT_SANS}" font-size="26" font-weight="900" fill="{C["text"]}">{esc(val)}</text>'
            + f'<text x="{tx + 70}" y="76" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{col}">{lbl}</text>'
            + f'<circle cx="{tx + tw - 18}" cy="36" r="3" fill="{col}">'
              f'<animate attributeName="opacity" values="0.25;1;0.25" dur="{2.5 + i * 0.45:.1f}s" repeatCount="indefinite"/>'
              f"</circle>"
        )

    hx, hy, hw, hh = 22, 108, W - 44, 156
    b.append(
        f'<rect x="{hx}" y="{hy}" width="{hw}" height="{hh}" rx="14" fill="#090408" stroke="{C["border"]}" stroke-width="1.2"/>'
        f'<text x="{hx + 18}" y="{hy + 22}" font-family="{FONT_SANS}" font-size="12.5" font-weight="800" letter-spacing="1.2" fill="{C["scarlet"]}">'
        f'✦  TSUKUYOMI CONTRIBUTION GRID</text>'
        f'<text x="{hx + 306}" y="{hy + 22}" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{C["gold"]}">'
        f'•  {stats["total_contributions"]} contributions in the last year</text>'
    )

    ramp = ["#1a0d14", "#47101f", "#8a162b", "#d91c38", "#ff4d63", "#f5c489"]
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

    b.append(
        f'<g clip-path="url(#calClip)">'
        f'<rect x="-60" y="{hy + 32}" width="64" height="118" fill="url(#scanBeam)">'
        f'<animate attributeName="x" values="-40;{W + 20}" dur="6.8s" repeatCount="indefinite"/>'
        f"</rect></g>"
    )

    bx, by, bw, bh = 22, 278, W - 44, 64
    b.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="14" fill="#10070d" stroke="{C["border"]}" stroke-width="1.2"/>')
    bar_x, bar_y, bar_w, bar_h = bx + 18, by + 15, bw - 36, 13
    b.append(f'<clipPath id="langBarClip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6.5"/></clipPath>')
    b.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6.5" fill="#1a0d14"/>')

    langs = stats.get("top_langs", [])
    cur_x = bar_x
    segs: list[str] = []
    for i, lg in enumerate(langs):
        seg_w = bar_w * lg["pct"] / 100.0
        if i == len(langs) - 1:
            seg_w = max(4.0, bar_x + bar_w - cur_x)
        segs.append(f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{lg["color"]}"/>')
        if cur_x > bar_x:
            segs.append(f'<rect x="{cur_x:.1f}" y="{bar_y}" width="1.6" height="{bar_h}" fill="#090408"/>')
        cur_x += seg_w
    b.append(f'<g clip-path="url(#langBarClip)">{"".join(segs)}</g>')

    lg_x, lg_y = bx + 18, by + 46
    for lg in langs:
        label = f"{lg['name']} {lg['pct']:.1f}%"
        b.append(
            f'<circle cx="{lg_x + 4}" cy="{lg_y - 3.5}" r="4.2" fill="{lg["color"]}"/>'
            f'<text x="{lg_x + 13}" y="{lg_y}" font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{C["subtext"]}">{esc(label)}</text>'
        )
        lg_x += 18 + len(label) * 7.2 + 16

    return svg_doc(W, H, defs, "".join(b), "GitHub Shinobi Stats & Tsukuyomi Grid")


# ---------------------------------------------------------------------------
# 7. Crimson Feathers & Genjutsu Wind Divider
# ---------------------------------------------------------------------------
def make_sakura_stream() -> str:
    W, H = 960, 68
    defs = f"""
  <linearGradient id="windLine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0">
    <stop offset="0%" stop-color="{C["crimson"]}" stop-opacity="0"/>
    <stop offset="30%" stop-color="{C["crimson"]}" stop-opacity="0.62"/>
    <stop offset="55%" stop-color="{C["scarlet"]}" stop-opacity="0.72"/>
    <stop offset="80%" stop-color="{C["gold"]}" stop-opacity="0.48"/>
    <stop offset="100%" stop-color="{C["crimson"]}" stop-opacity="0"/>
  </linearGradient>
"""
    static_feathers = "".join([
        f'<path d="{feather_path(0.68)}" transform="translate({px},{py}) rotate({rot})" fill="#0d0509" stroke="{col}" stroke-width="0.9" opacity="0.88"/>'
        for px, py, rot, col in [
            (95, 28, 32, C["scarlet"]),
            (225, 42, -45, C["crimson"]),
            (375, 22, 58, C["rose"]),
            (490, 36, -24, C["scarlet"]),
            (625, 24, 42, C["crimson"]),
            (755, 40, -52, C["rose"]),
            (865, 26, 20, C["scarlet"]),
        ]
    ])
    b = (
        f'<path d="M0,34 Q240,12 480,34 T960,34" fill="none" stroke="url(#windLine)" stroke-width="1.4" stroke-dasharray="14 10">'
        f'<animate attributeName="stroke-dashoffset" from="0" to="-96" dur="4.8s" repeatCount="indefinite"/>'
        f"</path>"
        f'<path d="M0,44 Q260,58 520,38 T960,44" fill="none" stroke="url(#windLine)" stroke-width="1.0" opacity="0.68" stroke-dasharray="10 14">'
        f'<animate attributeName="stroke-dashoffset" from="0" to="-96" dur="6.2s" repeatCount="indefinite"/>'
        f"</path>"
        + static_feathers
        + drifting_feathers(10, W, H, seed=77, min_scale=0.48, max_scale=0.9, min_dur=5.2, max_dur=9.2)
        + amaterasu_embers(8, 80, W - 80, 26, 62, seed=88)
    )
    return svg_doc(W, H, defs, b, "Drifting Crimson Feathers & Embers")


# ---------------------------------------------------------------------------
# 8. Footer — Blood-Moon Water Reflections & Crows Finale
# ---------------------------------------------------------------------------
def make_footer(stats: dict) -> str:
    W, H = 960, 212
    login = stats.get("login", "hembramnishant50-glitch")
    defs = f"""
  <linearGradient id="fSky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#050307"/>
    <stop offset="52%" stop-color="#1c060e"/>
    <stop offset="86%" stop-color="#5a0c1e"/>
    <stop offset="100%" stop-color="#9e142c"/>
  </linearGradient>
  <linearGradient id="fWater" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#3b0915"/>
    <stop offset="100%" stop-color="#070306"/>
  </linearGradient>
  <linearGradient id="fBorder" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{C["crimson"]}" stop-opacity="0.82"/>
    <stop offset="50%" stop-color="{C["scarlet"]}" stop-opacity="0.92"/>
    <stop offset="100%" stop-color="{C["gold"]}" stop-opacity="0.72"/>
  </linearGradient>
  <clipPath id="fClip"><rect x="0" y="0" width="{W}" height="{H}" rx="22"/></clipPath>
"""
    b: list[str] = ['<g clip-path="url(#fClip)">']
    b.append(f'<rect width="{W}" height="152" fill="url(#fSky)"/>')
    b.append(f'<rect y="152" width="{W}" height="{H - 152}" fill="url(#fWater)"/>')
    b.append(f'<line x1="0" y1="152" x2="{W}" y2="152" stroke="{C["scarlet"]}" stroke-width="1" opacity="0.34"/>')

    # Akatsuki clouds on left & right flanks
    b.append(akatsuki_cloud(136, 78, 0.96, 0.72))
    b.append(akatsuki_cloud(826, 86, 0.92, 0.70))

    # Distant silhouettes
    b.append('<path d="M0,152 Q180,122 360,152 Q580,136 780,148 Q880,124 960,140 L960,152 Z" fill="#100409"/>')

    # Water crimson moonlight shimmer ripples
    for i, (wx, wy, ww, col) in enumerate([
        (110, 168, 80, C["crimson"]), (410, 168, 140, C["scarlet"]),
        (442, 184, 76, C["gold"]), (760, 174, 92, C["crimson"]),
    ]):
        b.append(
            f'<line x1="{wx}" y1="{wy}" x2="{wx + ww}" y2="{wy}" stroke="{col}" stroke-width="2" stroke-linecap="round" opacity="0.30">'
            f'<animate attributeName="opacity" values="0.14;0.52;0.14" dur="{2.8 + i * 0.4:.1f}s" repeatCount="indefinite"/>'
            f"</line>"
        )

    b.append(animated_crow("M-40,118 Q320,66 640,118 T1020,86", 0.56, 12.0, -2.0, -6))
    b.append(drifting_feathers(8, W, H, seed=64, min_scale=0.45, max_scale=0.85, min_dur=6.0, max_dur=10.5))
    b.append(amaterasu_embers(10, 30, W - 30, 140, 206, seed=92))

    # Center obsidian sign-off card
    b.append(
        f'<rect x="268" y="38" width="424" height="96" rx="20" fill="#0d050a" fill-opacity="0.78" stroke="{C["crimson"]}" stroke-opacity="0.68" stroke-width="1.5"/>'
        + mangekyo_emblem(306, 86, 14.0, spin_dur=10.0)
        + mangekyo_emblem(654, 86, 14.0, spin_dur=10.0, reverse=True)
        + f'<text x="480" y="68" text-anchor="middle" font-family="{FONT_JP}" font-size="13" font-weight="700" letter-spacing="4" fill="{C["scarlet"]}">またね  •  鼬</text>'
        + f'<text x="480" y="95" text-anchor="middle" font-family="{FONT_SANS}" font-size="20" font-weight="800" letter-spacing="2.2" fill="{C["text"]}">THANKS FOR VISITING</text>'
        + f'<text x="480" y="117" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{C["gold"]}">github.com/{esc(login)}</text>'
    )

    b.append(f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="21" fill="none" stroke="url(#fBorder)" stroke-width="2.2"/>')
    b.append("</g>")
    return svg_doc(W, H, defs, "".join(b), "Itachi Uchiha Footer — Thanks for Visiting")


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------
LANG_COLORS = {
    "Lua": C["scarlet"],
    "Shell": C["gold"],
    "CSS": C["rose"],
    "Less": C["silver"],
    "Kotlin": C["crimson"],
    "Python": C["ember"],
    "TypeScript": C["silver"],
    "QML": C["gold"],
}


def main() -> int:
    stats = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    ASSETS.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, str] = {
        "hero-banner.svg": make_hero(stats),
        "sakura-stream.svg": make_sakura_stream(),
        "divider-sheet.svg": make_divider("CHARACTER SHEET", "忍プロファイル", C["scarlet"]),
        "divider-loadout.svg": make_divider("LOADOUT & TECH", "装備と忍術", C["gold"]),
        "divider-quests.svg": make_divider("FEATURED QUESTS", "Ｓ級任務", C["crimson"]),
        "divider-sidequests.svg": make_divider("SIDE QUESTS", "Ａ級任務", C["rose"]),
        "divider-stats.svg": make_divider("SHINOBI STATS", "戦績データ", C["scarlet"]),
        "player-card.svg": make_player_card(stats),
        "loadout.svg": make_loadout(),
        "stats-hud.svg": make_stats_hud(stats),
        "footer.svg": make_footer(stats),
    }

    feat_map = {r["name"]: r for r in stats.get("featured", [])}
    card_specs = [
        ("quest-coppernight.svg", "coppernight", "夜", "omarchy-coppernight-theme", "S-RANK", C["ember"], "Copper Night Theme", "OLED copper & mauve Omarchy rice"),
        ("quest-macchiato.svg", "macchiato", "珈琲", "omarchy-macchiato-core-theme", "A-RANK", C["crimson"], "Macchiato Core", "Solid-state Catppuccin Macchiato"),
        ("quest-lavender.svg", "lavender", "菫", "omarchy-lavender-theme", "A-RANK", C["scarlet"], "Lavender Theme", "Unified purple dark Omarchy rice"),
        ("quest-ronin.svg", "ronin", "浪", "omarchy-midnight-ronin", "B-RANK", C["rose"], "Midnight Ronin", "Dark late-night samurai rice"),
        ("quest-metaclean.svg", "metaclean", "盾", "MetaClean", "QUEST", C["gold"], "MetaClean", "Offline Android metadata stripper"),
        ("quest-eyecare.svg", "eyecare", "瞳", "omarchy-eyecare", "QUEST", C["crimson"], "Omarchy Eyecare", "20-20-20 Hyprland break manager"),
    ]

    for idx, (fname, ikey, jp_stamp, rname, rank, rcol, title, sub) in enumerate(card_specs):
        r = feat_map.get(rname, {})
        lang = r.get("lang") or "Config"
        lcol = LANG_COLORS.get(lang, C["silver"])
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
