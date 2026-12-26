#!/usr/bin/env python3
"""Makoto Shinkai anime-style animated SVG generator for Nishant's GitHub profile.

Standard library only. All live metrics come from data/profile_stats.json.
Produces a cohesive, full-page twilight-cinema UI:
  - hero-banner.svg
  - divider-{sheet,loadout,quests,sidequests,stats}.svg
  - about.svg
  - loadout.svg
  - quest-{coppernight,macchiato,lavender,ronin,metaclean,eyecare}.svg
  - mini-{repforge,sentinel,typing,tidy,browser,vega,radius,cherry}.svg
  - stats-hud.svg
  - footer.svg
"""
from __future__ import annotations

import html
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
W = 960

MINCHO = "'Noto Serif CJK JP','Hiragino Mincho ProN','Yu Mincho','Noto Serif JP',Georgia,serif"
SERIF = "Georgia,'Liberation Serif','Noto Serif','Times New Roman',serif"
SANS = "'Noto Sans','Adwaita Sans',ui-sans-serif,'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "'Maple Mono NF CN',ui-monospace,'SFMono-Regular',Menlo,monospace"

# Signature palette tokens
INK = "#070b22"
DEEP = "#0c1438"
TEXT = "#fbf7ff"
SOFT = "#d2dcfb"
MUTED = "#98a9df"
PINK = "#ffa6c8"
PEACH = "#ffb88c"
GOLD = "#ffe4a1"
CREAM = "#fff7e6"
CYAN = "#8be4ff"
VIOLET = "#b9a4ff"

SKIES = {
    "twilight": [
        (0.00, "#040826"),
        (0.18, "#0d1f66"),
        (0.38, "#244eb0"),
        (0.56, "#655db5"),
        (0.73, "#c76e9a"),
        (0.87, "#f59d78"),
        (1.00, "#ffe4a6"),
    ],
    "dawn": [
        (0.00, "#101a52"),
        (0.24, "#2d3c8c"),
        (0.48, "#7e5fa6"),
        (0.70, "#e18b88"),
        (0.87, "#ffbe85"),
        (1.00, "#fff0bd"),
    ],
    "noon": [
        (0.00, "#033499"),
        (0.22, "#0b5dd4"),
        (0.48, "#2c93f0"),
        (0.74, "#74c5fc"),
        (0.92, "#bce6ff"),
        (1.00, "#e8f7ff"),
    ],
    "wisteria": [
        (0.00, "#0f0a38"),
        (0.24, "#261d6e"),
        (0.48, "#563d9c"),
        (0.70, "#9768b8"),
        (0.87, "#d98fba"),
        (1.00, "#ffd2da"),
    ],
    "night": [
        (0.00, "#03061b"),
        (0.25, "#081240"),
        (0.50, "#142c6e"),
        (0.75, "#285099"),
        (0.92, "#5487c2"),
        (1.00, "#93c1e3"),
    ],
    "rain": [
        (0.00, "#0a1929"),
        (0.24, "#173044"),
        (0.50, "#2b5266"),
        (0.74, "#4f7a85"),
        (0.90, "#85abae"),
        (1.00, "#c2dad4"),
    ],
    "copper": [
        (0.00, "#100f33"),
        (0.24, "#2f2461"),
        (0.48, "#6f3a68"),
        (0.70, "#c45f5c"),
        (0.86, "#f59a58"),
        (1.00, "#ffe196"),
    ],
    "cherry": [
        (0.00, "#0b071e"),
        (0.32, "#241136"),
        (0.62, "#571d46"),
        (0.84, "#9d395c"),
        (1.00, "#e67c8a"),
    ],
    "divider": [
        (0.00, "#050a28"),
        (0.50, "#13215c"),
        (1.00, "#23367a"),
    ],
}

CLOUD_PALETTES = {
    "twilight": ("#fff9ee", "#ffcdb8", "#d78fa8", "#6f589c"),
    "dawn":     ("#fffaf0", "#ffd6a8", "#e59d8d", "#7b5e96"),
    "noon":     ("#ffffff", "#eef8ff", "#a7cde8", "#5b89bd"),
    "wisteria": ("#fff5fa", "#f8c8df", "#bc89c4", "#5b418e"),
    "night":    ("#d7e8ff", "#94b4e3", "#4b6da8", "#1d3166"),
    "copper":   ("#fff3da", "#ffc48f", "#d4736c", "#5e335c"),
}


def esc(s: object) -> str:
    return html.escape(str(s), quote=True)


def txt(
    x: float,
    y: float,
    s: object,
    size: float,
    fill: str = TEXT,
    font: str = SANS,
    anchor: str = "start",
    weight: int | str = 400,
    spacing: float = 0,
    opacity: float = 1.0,
    extra: str = "",
) -> str:
    op = f' opacity="{opacity:.2f}"' if opacity < 1.0 else ""
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    ex = f" {extra}" if extra else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" '
        f'font-weight="{weight}" text-anchor="{anchor}" fill="{fill}"{sp}{op}{ex}>'
        f"{esc(s)}</text>"
    )


def sky_grad(name: str, gid: str = "sky", x1: int = 0, y1: int = 0, x2: int = 0, y2: int = 1) -> str:
    stops = "".join(f'<stop offset="{o:.2f}" stop-color="{c}"/>' for o, c in SKIES[name])
    return f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stops}</linearGradient>'


def rad_grad(gid: str, stops: list[tuple[float, str, float]], cx: str = "50%", cy: str = "50%", r: str = "50%") -> str:
    s = "".join(f'<stop offset="{o:.2f}" stop-color="{c}" stop-opacity="{a:.2f}"/>' for o, c, a in stops)
    return f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


COMMON_DEFS = (
    '<filter id="softBlur" x="-30%" y="-30%" width="160%" height="160%">'
    '<feGaussianBlur stdDeviation="3.5"/></filter>'
    '<filter id="medBlur" x="-40%" y="-40%" width="180%" height="180%">'
    '<feGaussianBlur stdDeviation="8"/></filter>'
    '<filter id="bigBlur" x="-50%" y="-50%" width="200%" height="200%">'
    '<feGaussianBlur stdDeviation="16"/></filter>'
    '<filter id="textShadow" x="-10%" y="-30%" width="120%" height="160%">'
    '<feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="#050924" flood-opacity="0.65"/></filter>'
    '<filter id="glowIcon" x="-60%" y="-60%" width="220%" height="220%">'
    '<feGaussianBlur stdDeviation="4" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    + rad_grad("sunGlow", [(0.0, "#ffffff", 1.0), (0.14, "#fff6d6", 0.92), (0.35, "#ffcf94", 0.50), (0.68, "#ff9bb0", 0.16), (1.0, "#ff8da8", 0.0)])
    + rad_grad("moonGlow", [(0.0, "#ffffff", 0.95), (0.28, "#cfe6ff", 0.55), (0.65, "#6b9be0", 0.18), (1.0, "#3d66b0", 0.0)])
    + rad_grad("coolGlow", [(0.0, "#e6faff", 0.9), (0.4, "#8be4ff", 0.35), (1.0, "#4080ff", 0.0)])
    + rad_grad("redBloom", [(0.0, "#ff5c6e", 0.95), (0.45, "#ff263f", 0.45), (1.0, "#ff263f", 0.0)])
    + rad_grad("lampBokeh", [(0.0, "#fff4c9", 0.95), (0.4, "#ffb86e", 0.5), (1.0, "#ff8d4d", 0.0)])
    + rad_grad("cyanBokeh", [(0.0, "#e6fbff", 0.9), (0.45, "#74d8ff", 0.38), (1.0, "#4ea0ff", 0.0)])
    + rad_grad("pinkBokeh", [(0.0, "#fff0f6", 0.85), (0.45, "#ff9ac5", 0.35), (1.0, "#c878ff", 0.0)])
    + '<linearGradient id="cometTail" x1="0" y1="0" x2="1" y2="0">'
      '<stop offset="0" stop-color="#8be4ff" stop-opacity="0"/>'
      '<stop offset="0.35" stop-color="#8be4ff" stop-opacity="0.30"/>'
      '<stop offset="0.72" stop-color="#ffd0de" stop-opacity="0.68"/>'
      '<stop offset="0.93" stop-color="#fff4d6" stop-opacity="0.95"/>'
      '<stop offset="1" stop-color="#ffffff" stop-opacity="1"/></linearGradient>'
    + '<linearGradient id="cometCore" x1="0" y1="0" x2="1" y2="0">'
      '<stop offset="0" stop-color="#a5e9ff" stop-opacity="0"/>'
      '<stop offset="0.65" stop-color="#fff6e0" stop-opacity="0.85"/>'
      '<stop offset="1" stop-color="#ffffff" stop-opacity="1"/></linearGradient>'
    + '<linearGradient id="streak" x1="0" y1="0" x2="1" y2="0">'
      '<stop offset="0" stop-color="#8be4ff" stop-opacity="0"/>'
      '<stop offset="0.75" stop-color="#fff2f8" stop-opacity="0.8"/>'
      '<stop offset="1" stop-color="#ffffff" stop-opacity="1"/></linearGradient>'
    + '<linearGradient id="headlight" x1="1" y1="0.5" x2="0" y2="0.5">'
      '<stop offset="0" stop-color="#fff6cf" stop-opacity="0.62"/>'
      '<stop offset="0.5" stop-color="#ffe09e" stop-opacity="0.18"/>'
      '<stop offset="1" stop-color="#ffe09e" stop-opacity="0"/></linearGradient>'
    + '<linearGradient id="rayGrad" x1="0" y1="1" x2="0" y2="0">'
      '<stop offset="0" stop-color="#fff0c8" stop-opacity="0.42"/>'
      '<stop offset="0.6" stop-color="#ffd9c4" stop-opacity="0.10"/>'
      '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>'
    + '<linearGradient id="glassFill" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0" stop-color="#172052" stop-opacity="0.70"/>'
      '<stop offset="1" stop-color="#0a0f2e" stop-opacity="0.78"/></linearGradient>'
    + '<linearGradient id="glassEdge" x1="0" y1="0" x2="1" y2="1">'
      '<stop offset="0" stop-color="#ffffff" stop-opacity="0.52"/>'
      '<stop offset="0.35" stop-color="#ffd9e8" stop-opacity="0.22"/>'
      '<stop offset="0.7" stop-color="#8be4ff" stop-opacity="0.18"/>'
      '<stop offset="1" stop-color="#ffffff" stop-opacity="0.32"/></linearGradient>'
    + '<linearGradient id="flareBeam" x1="0" y1="0" x2="1" y2="0">'
      '<stop offset="0" stop-color="#8be4ff" stop-opacity="0"/>'
      '<stop offset="0.3" stop-color="#9fe8ff" stop-opacity="0.45"/>'
      '<stop offset="0.5" stop-color="#ffffff" stop-opacity="0.95"/>'
      '<stop offset="0.7" stop-color="#ffd8a8" stop-opacity="0.45"/>'
      '<stop offset="1" stop-color="#ff9ec4" stop-opacity="0"/></linearGradient>'
    + '<linearGradient id="mist" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0" stop-color="#ffd4d8" stop-opacity="0"/>'
      '<stop offset="0.55" stop-color="#ffc6be" stop-opacity="0.28"/>'
      '<stop offset="1" stop-color="#a898d4" stop-opacity="0.06"/></linearGradient>'
    + '<linearGradient id="coolMist" x1="0" y1="0" x2="0" y2="1">'
      '<stop offset="0" stop-color="#d2eeff" stop-opacity="0"/>'
      '<stop offset="0.6" stop-color="#b8e4ff" stop-opacity="0.32"/>'
      '<stop offset="1" stop-color="#7eb6e8" stop-opacity="0.08"/></linearGradient>'
)


def svg_doc(h: int, defs: str, body: str, title: str, w: int = W, radius: int = 16, border: bool = True) -> str:
    frame_stroke = ""
    if border:
        frame_stroke = (
            f'<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{radius - 0.5}" '
            f'fill="none" stroke="url(#glassEdge)" stroke-width="1"/>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
        f'<defs>{COMMON_DEFS}{defs}'
        f'<clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath></defs>'
        f'<g clip-path="url(#frame)">{body}</g>{frame_stroke}</svg>\n'
    )


def glass_panel(x: float, y: float, w: float, h: float, r: float = 14, op: float = 0.64, ticks: bool = True, accent: str | None = None) -> str:
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#090e2b" fill-opacity="{op:.2f}"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#glassFill)" fill-opacity="{op * 0.45:.2f}"/>',
        # subtle top inner sheen
        f'<line x1="{x + r}" y1="{y + 0.9}" x2="{x + w - r}" y2="{y + 0.9}" stroke="#ffffff" stroke-opacity="0.48" stroke-width="1"/>',
        f'<rect x="{x + 0.5}" y="{y + 0.5}" width="{w - 1}" height="{h - 1}" rx="{r}" fill="none" stroke="url(#glassEdge)" stroke-width="0.9"/>',
    ]
    if accent:
        out.append(f'<rect x="{x + r}" y="{y}" width="{min(56, w * 0.22):.1f}" height="2.2" rx="1.1" fill="{accent}" opacity="0.92"/>')
    if ticks:
        tl = 7
        col = "#fff4e6"
        out.append(
            f'<g stroke="{col}" stroke-opacity="0.45" stroke-width="1.1" fill="none">'
            f'<path d="M{x + 8},{y + 8 + tl} V{y + 8} H{x + 8 + tl}"/>'
            f'<path d="M{x + w - 8 - tl},{y + 8} H{x + w - 8} V{y + 8 + tl}"/>'
            f'<path d="M{x + 8},{y + h - 8 - tl} V{y + h - 8} H{x + 8 + tl}"/>'
            f'<path d="M{x + w - 8 - tl},{y + h - 8} H{x + w - 8} V{y + h - 8 - tl}"/>'
            f"</g>"
        )
    return "".join(out)


def starfield(n: int, w: float, h: float, seed: int, y0: float = 0, milky_way: bool = False) -> str:
    r = random.Random(seed)
    out: list[str] = []
    if milky_way:
        # Soft diagonal galactic haze band
        out.append(
            f'<g opacity="0.34" filter="url(#bigBlur)">'
            f'<path d="M{-40},{h * 0.85:.0f} Q{w * 0.35},{h * 0.35:.0f} {w * 0.65},{h * 0.22:.0f} T{w + 60},{-20}" '
            f'stroke="#a8c9ff" stroke-width="64" fill="none" stroke-linecap="round"/>'
            f'<path d="M{-20},{h * 0.78:.0f} Q{w * 0.38},{h * 0.32:.0f} {w * 0.68},{h * 0.18:.0f} T{w + 50},{-10}" '
            f'stroke="#ffd6ea" stroke-width="24" fill="none" stroke-linecap="round" opacity="0.65"/>'
            f"</g>"
        )
    tints = ["#ffffff", "#dceeff", "#fff2db", "#ffd6ea", "#c8e0ff"]
    for i in range(n):
        if milky_way and i < n // 3:
            t = r.random()
            px = t * w + r.gauss(0, 38)
            py = (1.0 - t) * h * 0.72 + r.gauss(0, 26)
            if not (y0 <= py <= h):
                continue
        else:
            px = r.uniform(0, w)
            py = y0 + (r.random() ** 1.35) * (h - y0)
        rad = r.choice([0.5, 0.7, 0.9, 1.1, 1.4])
        col = r.choice(tints)
        dur = r.uniform(2.4, 6.2)
        beg = r.uniform(0, dur)
        base_op = r.uniform(0.35, 0.95)
        if i % 19 == 0:
            # Tiny 4-point star sparkle
            sr = rad * 4.2
            out.append(
                f'<g transform="translate({px:.1f},{py:.1f})" opacity="{base_op:.2f}">'
                f'<animate attributeName="opacity" values="{base_op * 0.3:.2f};1;{base_op * 0.3:.2f}" dur="{dur:.1f}s" begin="-{beg:.1f}s" repeatCount="indefinite"/>'
                f'<path d="M0,{-sr:.1f} L{sr * 0.2:.1f},{-sr * 0.2:.1f} L{sr:.1f},0 L{sr * 0.2:.1f},{sr * 0.2:.1f} '
                f'L0,{sr:.1f} L{-sr * 0.2:.1f},{sr * 0.2:.1f} L{-sr:.1f},0 L{-sr * 0.2:.1f},{-sr * 0.2:.1f}Z" fill="{col}"/></g>'
            )
        else:
            out.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rad}" fill="{col}" opacity="{base_op:.2f}">'
                f'<animate attributeName="opacity" values="{base_op * 0.25:.2f};{min(1.0, base_op + 0.2):.2f};{base_op * 0.25:.2f}" '
                f'dur="{dur:.1f}s" begin="-{beg:.1f}s" repeatCount="indefinite"/></circle>'
            )
    return "".join(out)


def volumetric_cloud(
    x: float,
    base: float,
    width: float,
    height: float,
    seed: int,
    palette: str = "twilight",
    light_side: float = 1.0,
    drift: float = 12,
    dur: float = 44,
    opacity: float = 1.0,
) -> tuple[str, str]:
    """Build a sculpted Makoto Shinkai cumulonimbus cloud with layered rims & shadow folds.

    Returns (defs_snippet, body_snippet).
    """
    rim, lit, mid, shadow = CLOUD_PALETTES[palette]
    r = random.Random(seed)
    gid = f"cl{seed}"

    # Organic multi-tower cloud skeleton with solid dense core (zero gaps or holes!)
    n_puffs = 34
    puffs: list[tuple[float, float, float]] = []
    # Dense continuous flat-bottomed base lobes so clouds NEVER have internal holes
    for i in range(10):
        t = i / 9.0
        px = x + t * width
        rad = width * (0.095 + 0.04 * math.sin(math.pi * t))
        puffs.append((px, base - rad * 0.28, rad))
    for i in range(n_puffs):
        t = r.uniform(0.06, 0.94)
        ridge = math.sin(math.pi * t) ** 1.1
        tower = 0.30 * math.exp(-((t - 0.55) ** 2) / 0.05) + 0.18 * math.exp(-((t - 0.27) ** 2) / 0.035)
        dome = min(1.12, ridge + tower)
        px = x + t * width
        rad = width * r.uniform(0.085, 0.155) * (0.55 + dome * 0.58)
        py = base - r.uniform(0.12, 0.85) * height * dome - rad * 0.12
        puffs.append((px, py, rad))

    # Sculpted cumulus crest turrets
    for cx_t, cy_t, cr_t in (
        (0.50, 0.88, 0.125),
        (0.64, 0.74, 0.110),
        (0.35, 0.70, 0.105),
        (0.78, 0.52, 0.095),
        (0.20, 0.45, 0.088),
        (0.56, 0.48, 0.150),
        (0.42, 0.42, 0.145),
    ):
        puffs.append((x + width * cx_t + r.uniform(-5, 5), base - height * cy_t, width * cr_t))

    # Clip strictly above flat cloud base (base + 4px) so puffy circles never droop awkwardly below horizon
    clip_circles = "".join(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rad:.1f}"/>' for px, py, rad in puffs)
    rx = x - width * 0.25
    ry = base - height - width * 0.28
    rw = width * 1.5
    rh = height + width * 0.32
    defs = (
        f'<linearGradient id="{gid}body" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0.00" stop-color="{rim}"/>'
        f'<stop offset="0.16" stop-color="{lit}"/>'
        f'<stop offset="0.52" stop-color="{mid}"/>'
        f'<stop offset="0.88" stop-color="{shadow}"/>'
        f'<stop offset="1.00" stop-color="{shadow}"/></linearGradient>'
        f'<linearGradient id="{gid}glowTop" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0.00" stop-color="{rim}" stop-opacity="0.95"/>'
        f'<stop offset="0.45" stop-color="{lit}" stop-opacity="0.35"/>'
        f'<stop offset="1.00" stop-color="{mid}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="{gid}under" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0.00" stop-color="{mid}" stop-opacity="0"/>'
        f'<stop offset="0.50" stop-color="{shadow}" stop-opacity="0.55"/>'
        f'<stop offset="1.00" stop-color="{shadow}" stop-opacity="0.92"/></linearGradient>'
        f'<clipPath id="{gid}base"><rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{base - ry + 2:.1f}"/></clipPath>'
        f'<clipPath id="{gid}clip">{clip_circles}</clipPath>'
    )

    sx = 3.6 * light_side
    # Subtle outer sunlit atmospheric rim (softly feathered, not a hard sticker outline!)
    rim_layer = "".join(
        f'<circle cx="{px + sx:.1f}" cy="{py - 3.0:.1f}" r="{rad + 0.8:.1f}" fill="{rim}"/>'
        for px, py, rad in puffs
    )
    # Soft painterly internal shadow folds & sunlit billow crests (heavily blurred so ZERO bubble circles show!)
    shadow_blobs = "".join(
        f'<ellipse cx="{px - sx * 3.8:.1f}" cy="{py + rad * 0.42:.1f}" rx="{rad * 1.15:.1f}" ry="{rad * 0.72:.1f}" fill="{shadow}" opacity="0.52"/>'
        for px, py, rad in puffs[::3]
        if py > base - height * 0.78
    )
    crest_blobs = "".join(
        f'<ellipse cx="{px + sx * 2.8:.1f}" cy="{py - rad * 0.25:.1f}" rx="{rad * 0.92:.1f}" ry="{rad * 0.56:.1f}" fill="{rim}" opacity="0.48"/>'
        for px, py, rad in puffs[::2]
        if py < base - height * 0.46
    )
    anim = (
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="0,0;{drift:.1f},0;0,0" dur="{dur:.1f}s" repeatCount="indefinite"/>'
        if drift else ""
    )
    body = (
        f'<g opacity="{opacity:.2f}">{anim}'
        f'<g clip-path="url(#{gid}base)">'
        # Soft luminous backlit halo behind entire cloud crest
        f'<g opacity="0.34" filter="url(#medBlur)">{rim_layer}</g>'
        # Crisp thin silver-cream sunlit rim peeking only along the light-facing crest
        f'<g opacity="0.88">{rim_layer}</g>'
        # Smooth painterly cloud interior
        f'<g clip-path="url(#{gid}clip)">'
        f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" fill="url(#{gid}body)"/>'
        f'<g filter="url(#bigBlur)">{shadow_blobs}</g>'
        f'<g filter="url(#medBlur)">{crest_blobs}</g>'
        # Soft atmospheric flat-base shadow gradient
        f'<rect x="{rx:.1f}" y="{base - height * 0.44:.1f}" width="{rw:.1f}" height="{height * 0.52:.1f}" fill="url(#{gid}under)"/>'
        f"</g></g></g>"
    )
    return defs, body


def crepuscular_rays(ox: float, oy: float, angles_deg: list[tuple[float, float]], length: float = 520, opacity: float = 0.55) -> str:
    """Soft volumetric god rays fanning from (ox, oy) upward."""
    beams = []
    for deg, spread in angles_deg:
        a1 = math.radians(deg - spread)
        a2 = math.radians(deg + spread)
        x1 = ox + math.cos(a1) * length
        y1 = oy + math.sin(a1) * length
        x2 = ox + math.cos(a2) * length
        y2 = oy + math.sin(a2) * length
        beams.append(f'<polygon points="{ox:.1f},{oy:.1f} {x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" fill="url(#rayGrad)"/>')
    return (
        f'<g opacity="{opacity:.2f}" filter="url(#softBlur)">'
        f'<animate attributeName="opacity" values="{opacity * 0.78:.2f};{opacity:.2f};{opacity * 0.78:.2f}" dur="9s" repeatCount="indefinite"/>'
        f'{"".join(beams)}</g>'
    )


def tiamat_comet(cx: float, cy: float, length: float = 280, angle_deg: float = 22, seed: int = 19) -> str:
    """Iconic Makoto Shinkai splitting comet streaking across the twilight sky."""
    r = random.Random(seed)
    sparks = "".join(
        f'<circle cx="{-r.uniform(12, length * 0.85):.1f}" cy="{r.uniform(-16, 16):.1f}" '
        f'r="{r.uniform(0.6, 1.8):.1f}" fill="{r.choice(["#ffffff", "#ffe8c4", "#a8eeff", "#ffc2dc"])}" opacity="{r.uniform(0.35, 0.9):.2f}"/>'
        for _ in range(26)
    )
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({angle_deg:.1f})">'
        # Wide iridescent outer ion tail
        f'<polygon points="0,0 {-length:.1f},-22 {-length * 0.92:.1f},14" fill="url(#cometTail)" opacity="0.48" filter="url(#softBlur)"/>'
        # Secondary split fragment tail (Your Name homage)
        f'<g transform="translate(-26,11) rotate(5)">'
        f'<polygon points="0,0 {-length * 0.68:.1f},-6 {-length * 0.64:.1f},5" fill="url(#cometTail)" opacity="0.72"/>'
        f'<circle cx="0" cy="0" r="2.6" fill="#fff6d9"/>'
        f'<circle cx="0" cy="0" r="8" fill="url(#sunGlow)" opacity="0.75"/></g>'
        # Main razor-bright dust & ion tail
        f'<polygon points="0,0 {-length:.1f},-7 {-length:.1f},6" fill="url(#cometTail)" opacity="0.90"/>'
        f'<polygon points="0,0 {-length * 0.72:.1f},-2.2 {-length * 0.72:.1f},2.2" fill="url(#cometCore)"/>'
        f'{sparks}'
        # Pulsing glowing coma head
        f'<circle cx="0" cy="0" r="24" fill="url(#sunGlow)" opacity="0.88">'
        f'<animate attributeName="opacity" values="0.72;1;0.72" dur="3.6s" repeatCount="indefinite"/></circle>'
        f'<circle cx="0" cy="0" r="8" fill="url(#coolGlow)" opacity="0.85"/>'
        f'<circle cx="0" cy="0" r="3.6" fill="#ffffff"/>'
        f'<path d="M-24,0 L0,-1.1 L24,0 L0,1.1Z" fill="#ffffff" opacity="0.85"/>'
        f'<path d="M0,-16 L1.0,0 L0,16 L-1.0,0Z" fill="#ffffff" opacity="0.70"/>'
        f"</g>"
    )


def anamorphic_flare(x: float, y: float, size: float = 115, beam_w: float = 380, ghosts: bool = True, op: float = 0.92) -> str:
    """Cinema-grade anamorphic lens flare with chromatic ghost rings and bokeh discs."""
    parts = [
        f'<g opacity="{op:.2f}">',
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size:.1f}" fill="url(#sunGlow)">'
        f'<animate attributeName="opacity" values="0.80;1;0.80" dur="5.5s" repeatCount="indefinite"/></circle>',
        # Horizontal anamorphic streak
        f'<rect x="{x - beam_w / 2:.1f}" y="{y - 2.2:.1f}" width="{beam_w:.1f}" height="4.4" fill="url(#flareBeam)" opacity="0.78"/>',
        f'<rect x="{x - beam_w * 0.36:.1f}" y="{y - 0.9:.1f}" width="{beam_w * 0.72:.1f}" height="1.8" fill="#ffffff" opacity="0.78"/>',
    ]
    if ghosts:
        for dx, dy, rad, col, go in (
            (-62, 22, 11, CYAN, 0.24),
            (-118, 42, 22, PINK, 0.16),
            (-168, 60, 7, GOLD, 0.30),
            (-230, 82, 32, VIOLET, 0.11),
            (58, -19, 10, GOLD, 0.22),
            (114, -36, 16, CYAN, 0.14),
        ):
            parts.append(f'<circle cx="{x + dx:.1f}" cy="{y + dy:.1f}" r="{rad}" fill="{col}" opacity="{go:.2f}"/>')
            if rad >= 16:
                parts.append(f'<circle cx="{x + dx:.1f}" cy="{y + dy:.1f}" r="{rad + 3}" fill="none" stroke="{col}" stroke-width="1.2" opacity="{go * 0.75:.2f}"/>')
    parts.append("</g>")
    return "".join(parts)


def shooting_star(x: float, y: float, dur: float = 9.5, begin: float = 0.0, length: float = 135, angle: float = 21) -> str:
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle})">'
        f'<g opacity="0">'
        f'<animateTransform attributeName="transform" type="translate" values="0,0;310,0;310,0" '
        f'keyTimes="0;0.20;1" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;1;0.85;0;0" '
        f'keyTimes="0;0.04;0.14;0.22;1" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
        f'<rect x="{-length:.1f}" y="-1.1" width="{length:.1f}" height="2.2" fill="url(#streak)"/>'
        f'<circle r="2.4" fill="#ffffff"/>'
        f'<circle r="7" fill="url(#coolGlow)" opacity="0.7"/>'
        f"</g></g>"
    )


def sakura_petals(n: int, w: float, h: float, seed: int, scale_mult: float = 1.0) -> str:
    r = random.Random(seed)
    out = []
    cols = ["#ffd1e3", "#ffc0d8", "#ffe4ef", "#ffafc9"]
    for _ in range(n):
        x = r.uniform(-50, w + 30)
        d = r.uniform(9, 17)
        s = r.uniform(0.55, 1.2) * scale_mult
        b = -r.uniform(0, d)
        op = r.uniform(0.55, 0.94)
        col = r.choice(cols)
        dx1 = r.uniform(35, 95)
        dx2 = r.uniform(80, 150)
        out.append(
            f'<g opacity="{op:.2f}">'
            f'<animateMotion path="M{x:.0f},-24 q{dx1:.0f},{h * 0.36:.0f} {dx1 * 0.5:.0f},{h * 0.58:.0f} t{dx2:.0f},{h * 0.58:.0f}" '
            f'dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/>'
            f'<path transform="scale({s:.2f})" d="M0,-7 C6,-6 7,2.8 1.5,7 L0,4.2 L-1.5,7 C-7,2.8 -6,-6 0,-7Z" fill="{col}">'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" '
            f'dur="{r.uniform(3.2, 6.8):.1f}s" additive="sum" repeatCount="indefinite"/></path></g>'
        )
    return "".join(out)


def light_motes(n: int, w: float, h: float, seed: int, y_min: float = 0.25) -> str:
    r = random.Random(seed)
    out = []
    cols = [CREAM, GOLD, PEACH, CYAN, PINK]
    for _ in range(n):
        x = r.uniform(16, w - 16)
        y = r.uniform(h * y_min, h - 10)
        rad = r.uniform(1.0, 2.8)
        d = r.uniform(4.5, 9.0)
        b = r.uniform(0, d)
        col = r.choice(cols)
        out.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad:.1f}" fill="{col}" opacity="0">'
            f'<animate attributeName="opacity" values="0;0.78;0" dur="{d:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;{r.uniform(-12, 12):.0f},{r.uniform(-24, -8):.0f}" '
            f'dur="{d:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/></circle>'
        )
    return "".join(out)


def torii_gate(x: float, y: float, scale: float = 1.0, color: str = "#1c1338") -> str:
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) scale({scale:.2f})" fill="{color}">'
        f'<path d="M-24,-34 Q0,-29 24,-34 L26,-30 Q0,-25 -26,-30Z"/>'
        f'<rect x="-18" y="-23" width="36" height="3.2" rx="1"/>'
        f'<rect x="-13" y="-29" width="4.2" height="31" rx="0.8"/>'
        f'<rect x="8.8" y="-29" width="4.2" height="31" rx="0.8"/>'
        f'<rect x="-2.2" y="-29" width="4.4" height="7" rx="0.5"/>'
        f"</g>"
    )


def detailed_pole(x: float, base_y: float, top_y: float, side: float = 1.0) -> str:
    """Detailed Japanese concrete utility pole with insulators & transformer drum."""
    out = [
        f'<g stroke="{INK}" fill="{INK}">',
        f'<path d="M{x - 3.2},{base_y} L{x - 1.8},{top_y} L{x + 1.8},{top_y} L{x + 3.2},{base_y}Z" stroke="none"/>',
        # Crossarms
        f'<rect x="{x - 28}" y="{top_y + 11}" width="56" height="3.2" rx="1" stroke="none"/>',
        f'<rect x="{x - 22}" y="{top_y + 27}" width="44" height="2.8" rx="1" stroke="none"/>',
        # Diagonal brace
        f'<line x1="{x}" y1="{top_y + 27}" x2="{x - 16 * side}" y2="{top_y + 13}" stroke-width="1.3"/>',
        # Ceramic insulators
        f'<rect x="{x - 24}" y="{top_y + 7}" width="2.8" height="4.2" rx="1" stroke="none"/>',
        f'<rect x="{x - 12}" y="{top_y + 7}" width="2.8" height="4.2" rx="1" stroke="none"/>',
        f'<rect x="{x + 9.2}" y="{top_y + 7}" width="2.8" height="4.2" rx="1" stroke="none"/>',
        f'<rect x="{x + 21.2}" y="{top_y + 7}" width="2.8" height="4.2" rx="1" stroke="none"/>',
        # Cylindrical transformer drum
        f'<rect x="{x + 4 * side - (5 if side < 0 else 0)}" y="{top_y + 38}" width="10" height="16" rx="2.5" stroke="none"/>',
        f"</g>",
    ]
    return "".join(out)


def shinkai_train(y_top: float = 342) -> str:
    """Detailed 3-car Japanese commuter train with pantographs & glowing headlight cone."""
    cars = []
    for c in range(3):
        ox = c * 144
        is_lead = (c == 0)
        # Beveled nose on leading left car
        if is_lead:
            body_path = (
                f'<path d="M{ox + 16},{y_top} H{ox + 136} V{y_top + 36} H{ox + 2} '
                f'Q{ox},{y_top + 22} {ox + 10},{y_top + 6} Q{ox + 13},{y_top} {ox + 16},{y_top}Z" fill="#e8edff"/>'
            )
            front_glass = (
                f'<path d="M{ox + 13},{y_top + 7} H{ox + 22} V{y_top + 20} H{ox + 7}Z" fill="#ffe6a8"/>'
                f'<circle cx="{ox + 5}" cy="{y_top + 28}" r="2.2" fill="#fff9db"/>'
                f'<polygon points="{ox + 4},{y_top + 28} {ox - 125},{y_top + 8} {ox - 125},{y_top + 48}" fill="url(#headlight)"/>'
            )
        else:
            body_path = f'<rect x="{ox}" y="{y_top}" width="138" height="36" rx="4" fill="#e8edff"/>'
            front_glass = ""
        # Livery stripe (coral + deep cobalt)
        stripe = (
            f'<rect x="{ox + (3 if is_lead else 0)}" y="{y_top + 24}" width="{133 if is_lead else 138}" height="3.2" fill="#ff7d6b"/>'
            f'<rect x="{ox + (2 if is_lead else 0)}" y="{y_top + 28}" width="{134 if is_lead else 138}" height="2.4" fill="#2c4e9e"/>'
            f'<rect x="{ox + (8 if is_lead else 0)}" y="{y_top + 33}" width="{126 if is_lead else 136}" height="4" fill="#182047"/>'
        )
        # Warm glowing roof highlight edge
        roof = f'<line x1="{ox + (16 if is_lead else 2)}" y1="{y_top + 0.8}" x2="{ox + 136}" y2="{y_top + 0.8}" stroke="#ffffff" stroke-opacity="0.9" stroke-width="1.2"/>'
        # Interior windows with warm golden light
        wins = "".join(
            f'<rect x="{ox + (28 if is_lead else 10) + i * 19}" y="{y_top + 7}" width="14" height="13" rx="2" fill="#ffeaad"/>'
            f'<rect x="{ox + (28 if is_lead else 10) + i * 19}" y="{y_top + 7}" width="14" height="3.5" rx="1" fill="#fffaf0"/>'
            for i in range(6 if not is_lead else 5)
        )
        # Pantograph on middle car
        panto = ""
        if c == 1:
            px = ox + 68
            panto = (
                f'<g stroke="#2a3060" stroke-width="1.4" fill="none">'
                f'<path d="M{px - 10},{y_top} L{px - 18},{y_top - 8} L{px},{y_top - 16} L{px + 18},{y_top - 8} L{px + 10},{y_top}"/>'
                f'<line x1="{px - 12}" y1="{y_top - 16}" x2="{px + 12}" y2="{y_top - 16}" stroke-width="1.8"/>'
                f"</g>"
            )
        # Coupler between cars
        coupler = f'<rect x="{ox + 138}" y="{y_top + 22}" width="6" height="10" fill="#131838"/>' if c < 2 else ""
        # Under-carriage bogies
        bogies = (
            f'<circle cx="{ox + 28}" cy="{y_top + 37}" r="3.2" fill="#0d112e"/>'
            f'<circle cx="{ox + 110}" cy="{y_top + 37}" r="3.2" fill="#0d112e"/>'
        )
        cars.append(panto + body_path + roof + wins + stripe + front_glass + bogies + coupler)

    return (
        '<g>'
        '<animateTransform attributeName="transform" type="translate" '
        'values="1080,0;-480,0;-480,0" keyTimes="0;0.62;1" dur="19s" begin="-7.2s" repeatCount="indefinite"/>'
        + "".join(cars)
        + "</g>"
    )


def make_hero(stats: dict) -> str:
    H = 476
    defs = [sky_grad("twilight", "heroSky")]

    # Sculpted towering Makoto Shinkai cumulonimbus clouds framing the sunlit center horizon
    c1_d, c1_b = volumetric_cloud(575, 360, 445, 215, seed=101, palette="twilight", light_side=-1.0, drift=11, dur=46)
    c2_d, c2_b = volumetric_cloud(-65, 364, 390, 170, seed=102, palette="twilight", light_side=1.0, drift=-10, dur=52, opacity=0.95)
    c3_d, c3_b = volumetric_cloud(270, 368, 350, 96, seed=103, palette="twilight", light_side=0.5, drift=8, dur=40, opacity=0.78)
    defs += [c1_d, c2_d, c3_d]

    b: list[str] = [
        f'<rect width="{W}" height="{H}" fill="url(#heroSky)"/>',
        starfield(115, W, 240, seed=7, milky_way=True),
        shooting_star(165, 58, dur=12, begin=2.5, length=120, angle=20),
        shooting_star(720, 44, dur=10, begin=6.2, length=110, angle=24),
        # Iconic splitting Tiamat comet arcing across the upper sky
        tiamat_comet(362, 108, length=310, angle_deg=17, seed=42),
        # Crepuscular god rays radiating from the horizon sun behind the clouds
        crepuscular_rays(695, 315, [(-138, 4.5), (-120, 5.5), (-98, 4.0), (-74, 5.0), (-52, 4.5)], length=540, opacity=0.52),
        # Glowing sunset behind mountain gap
        '<circle cx="695" cy="316" r="145" fill="url(#sunGlow)" opacity="0.88"/>',
        c2_b,
        c1_b,
        c3_b,
        # Soft luminous horizon mist separating clouds and mountains
        f'<rect x="0" y="290" width="{W}" height="90" fill="url(#mist)"/>',
    ]

    # Atmospheric perspective mountain layers (4 distinct ridges)
    b.append(
        '<path d="M0,334 Q95,296 190,322 T385,302 T580,330 T785,298 T960,318 V476 H0Z" fill="#6b5fa6" opacity="0.62"/>'
        '<path d="M0,348 Q125,314 250,342 T510,320 T745,342 T960,314 V476 H0Z" fill="#3e397a" opacity="0.85"/>'
        '<path d="M0,362 Q140,334 295,358 T620,344 T860,326 L960,338 V476 H0Z" fill="#212257"/>'
    )

    # Distant hillside radio tower with blinking red aviation light
    b.append(
        '<g transform="translate(215,326)">'
        '<path d="M-7,30 L0,-24 L7,30 M-5,18 H5 M-3,6 H3 M-1.5,-6 H1.5" stroke="#2c2e68" stroke-width="1.2" fill="none"/>'
        '<circle cx="0" cy="-24" r="5" fill="url(#redBloom)">'
        '<animate attributeName="opacity" values="1;0.15;1" dur="2.2s" repeatCount="indefinite"/></circle>'
        '<circle cx="0" cy="-24" r="1.4" fill="#ffb8bf"/></g>'
    )
    # Distant hillside Torii gate glowing softly against the sunset haze
    b.append(torii_gate(820, 342, scale=0.68, color="#2b1e4d"))

    # Detailed Japanese hillside town silhouette with pitched roofs & warm glowing windows
    r = random.Random(18)
    x = -6
    town_parts = []
    while x < W + 12:
        bw = r.randint(20, 48)
        bh = r.randint(18, 46)
        by = 378 - bh
        bcol = r.choice(["#10153d", "#141a4a", "#0d1234"])
        if r.random() < 0.35:
            # Traditional gabled house roof
            town_parts.append(
                f'<polygon points="{x - 3},{by + 6} {x + bw / 2},{by - 7} {x + bw + 3},{by + 6}" fill="#0a0e2b"/>'
            )
        town_parts.append(f'<rect x="{x}" y="{by}" width="{bw}" height="{bh + 8}" fill="{bcol}"/>')
        # Subtle warm sunlit roof edge
        town_parts.append(f'<line x1="{x}" y1="{by}" x2="{x + bw}" y2="{by}" stroke="#ffb999" stroke-opacity="0.22" stroke-width="0.9"/>')
        # Tiny rooftop antenna
        if r.random() < 0.25:
            ax = x + r.randint(5, bw - 5)
            town_parts.append(f'<path d="M{ax},{by} V{by - 9} M{ax - 4},{by - 6} H{ax + 4}" stroke="#18204d" stroke-width="0.9"/>')
        # Twinkling warm windows
        for wy in range(by + 6, 372, 9):
            for wx in range(x + 4, x + bw - 5, 8):
                if r.random() < 0.30:
                    wc = r.choice(["#ffdf96", "#ffc480", "#fff2cc", "#8be4ff"])
                    town_parts.append(f'<rect x="{wx}" y="{wy}" width="3.4" height="4.4" rx="0.5" fill="{wc}" opacity="{r.uniform(0.55, 0.96):.2f}"/>')
        x += bw + r.randint(0, 5)
    b.append("".join(town_parts))

    # Elevated railway viaduct with subtle pillars + overhead catenary wire
    b.append(
        f'<line x1="0" y1="326" x2="{W}" y2="326" stroke="{INK}" stroke-width="0.8" opacity="0.65"/>'
        f'{shinkai_train(y_top=342)}'
        f'<rect x="0" y="380" width="{W}" height="10" fill="{INK}"/>'
        f'<line x1="0" y1="380.6" x2="{W}" y2="380.6" stroke="#ffba94" stroke-opacity="0.58" stroke-width="1"/>'
        # Shimmering quiet lake / river band beneath the viaduct reflecting city lights & sunset
        f'<rect x="0" y="390" width="{W}" height="86" fill="#080d29"/>'
        f'<linearGradient id="heroWater" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#1d2b66"/><stop offset="0.45" stop-color="#0d153e"/><stop offset="1" stop-color="#06091f"/></linearGradient>'
        f'<rect x="0" y="390" width="{W}" height="86" fill="url(#heroWater)"/>'
    )
    # Animated shimmering sunset & city light reflections on water
    rr = random.Random(99)
    for _ in range(38):
        wy = rr.uniform(394, 466)
        wx = 695 + rr.uniform(-1, 1) * (25 + (wy - 390) * 3.8)
        lw = rr.uniform(10, 48)
        col = rr.choice([GOLD, PEACH, PINK, CYAN])
        dur = rr.uniform(2.4, 5.2)
        b.append(
            f'<rect x="{wx - lw / 2:.1f}" y="{wy:.1f}" width="{lw:.1f}" height="1.5" rx="0.7" fill="{col}" opacity="0.55">'
            f'<animate attributeName="opacity" values="0.14;0.82;0.14" dur="{dur:.1f}s" begin="-{rr.uniform(0, dur):.1f}s" repeatCount="indefinite"/></rect>'
        )
    # Viaduct concrete piers dipping into water
    for px in range(55, W, 118):
        b.append(f'<rect x="{px}" y="390" width="14" height="30" fill="#0a0e29" opacity="0.9"/>')

    # Foreground framing power lines & poles neatly BELOW the title pill!
    b.append(
        '<g stroke="#080b24" fill="none" stroke-width="1.05" opacity="0.72">'
        '<path d="M-30,278 Q28,300 78,274"/>'
        '<path d="M-30,294 Q28,316 78,290"/>'
        '<path d="M882,272 Q935,296 990,276"/>'
        '<path d="M882,288 Q935,312 990,292"/>'
        # Graceful low catenary spanning beneath the town horizon
        '<path d="M78,290 Q480,356 882,288" stroke-width="0.85" opacity="0.48"/>'
        '<path d="M78,274 Q480,340 882,272" stroke-width="0.75" opacity="0.38"/>'
        "</g>"
        + detailed_pole(78, 476, 260, side=1.0)
        + detailed_pole(882, 476, 258, side=-1.0)
    )

    # Classic Japanese railway crossing (fumikiri) framing bottom-right
    b.append(
        '<g>'
        f'<path d="M926,476 V322" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M907,310 L945,336 M945,310 L907,336" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
        f'<path d="M907,310 L945,336 M945,310 L907,336" stroke="#ffdf7a" stroke-width="5.2" stroke-linecap="round"/>'
        # Barrier arm striped yellow/dark
        '<path d="M838,390 L926,386" stroke="#ffcf61" stroke-width="3.6" stroke-linecap="round"/>'
        '<path d="M846,389.6 L856,389.2 M870,388.6 L880,388.2 M894,387.5 L904,387.1" stroke="#0d112b" stroke-width="3.6"/>'
    )
    for i, lx in enumerate((914, 938)):
        b.append(
            f'<circle cx="{lx}" cy="356" r="14" fill="url(#redBloom)">'
            f'<animate attributeName="opacity" values="0.95;0.08;0.95" dur="1.2s" begin="{i * 0.6:.1f}s" repeatCount="indefinite"/></circle>'
            f'<circle cx="{lx}" cy="356" r="6.4" fill="#ff3c52" stroke="{INK}" stroke-width="2.4">'
            f'<animate attributeName="opacity" values="1;0.2;1" dur="1.2s" begin="{i * 0.6:.1f}s" repeatCount="indefinite"/></circle>'
        )
    b.append("</g>")

    # Atmospheric soft lens flare + drifting petals + golden dust motes
    b.append(anamorphic_flare(695, 312, size=105, beam_w=460, ghosts=True, op=0.88))
    b.append(sakura_petals(24, W, H, seed=31))
    b.append(light_motes(20, W, H, seed=71, y_min=0.22))

    # Subtle radial readability vignette behind center cinema typography
    b.append(
        '<ellipse cx="480" cy="186" rx="340" ry="126" fill="#070c2e" opacity="0.28" filter="url(#bigBlur)"/>'
    )

    # Cinema film-poster typography (clean, crisp drop shadow — NO muddy stroke halos!)
    sh = 'filter="url(#textShadow)"'
    b += [
        # Delicate top cinema hairline + Japanese epigraph
        '<line x1="230" y1="74" x2="318" y2="74" stroke="#ffe4a1" stroke-opacity="0.55" stroke-width="0.9"/>',
        '<line x1="642" y1="74" x2="730" y2="74" stroke="#ffe4a1" stroke-opacity="0.55" stroke-width="0.9"/>',
        txt(480, 79, "空 の 向 こ う へ 、 コ ー ド を 。", 16, GOLD, MINCHO, "middle", 500, 3, extra=sh),
        txt(480, 178, "NISHANT", 84, TEXT, SERIF, "middle", 400, 18, extra=sh),
        txt(480, 212, "ニ シャ ン ト", 18, CREAM, MINCHO, "middle", 500, 9, 0.95, extra=sh),
        # Frosted thin pill subtitle for razor-sharp contrast
        '<rect x="218" y="232" width="524" height="32" rx="16" fill="#070c2e" fill-opacity="0.46" stroke="#ffffff" stroke-opacity="0.28" stroke-width="0.9"/>',
        txt(480, 253, "Student  ·  Linux Ricer  ·  Omarchy Theme Maker  ·  Android Learner", 13.2, TEXT, SANS, "middle", 500, 0.5),
        # Quiet bottom cinema credit line with soft dark scrim so water glints never interfere
        '<rect x="280" y="428" width="400" height="32" rx="16" fill="#060a24" fill-opacity="0.55" filter="url(#softBlur)"/>',
        txt(480, 449, "Beyond the sky, one commit at a time", 13, SOFT, SERIF, "middle", 400, 2.2, 0.96, extra='font-style="italic" filter="url(#textShadow)"'),
    ]

    # Subtle outer cinema crop corner marks
    b.append(
        '<g stroke="#ffffff" stroke-opacity="0.34" stroke-width="1" fill="none">'
        '<path d="M18,34 V18 H34"/><path d="M926,18 H942 V34"/>'
        '<path d="M18,442 V458 H34"/><path d="M926,458 H942 V442"/></g>'
    )
    return svg_doc(H, "".join(defs), "".join(b), "Nishant: twilight comet sky over a Japanese railway town")


def make_divider(num: str, jp: str, en: str, accent: str = PINK) -> str:
    H = 68
    defs = sky_grad("divider", "divSky", x1=0, y1=0, x2=1, y2=0)
    b = [
        f'<rect width="{W}" height="{H}" fill="url(#divSky)"/>',
        starfield(34, W, H, seed=len(en) * 7 + 3),
        shooting_star(48, 12, dur=13, begin=1.5, length=90, angle=14),
        # Subtle glowing central radial wash behind title
        f'<ellipse cx="480" cy="34" rx="220" ry="30" fill="{accent}" opacity="0.10" filter="url(#bigBlur)"/>',
        # Elegant tapered diamond divider lines
        f'<path d="M96,34 L250,33.2 L352,34 L250,34.8Z" fill="{accent}" opacity="0.72"/>',
        f'<path d="M608,34 L710,33.2 L864,34 L710,34.8Z" fill="{accent}" opacity="0.72"/>',
        f'<polygon points="364,34 369,29.5 374,34 369,38.5" fill="{GOLD}" opacity="0.88"/>',
        f'<polygon points="586,34 591,29.5 596,34 591,38.5" fill="{GOLD}" opacity="0.88"/>',
        # Chapter number tag on far edges
        txt(44, 38, num, 11, GOLD, MONO, "start", 600, 2, 0.72),
        txt(916, 38, "✦", 11, GOLD, SANS, "end", 400, 0, 0.72),
        # Center bilingual title
        txt(480, 33, jp, 21, TEXT, MINCHO, "middle", 600, 8, extra='filter="url(#textShadow)"'),
        txt(480, 53, en.upper(), 9.5, CYAN, SANS, "middle", 700, 5.2, 0.92),
    ]
    return svg_doc(H, defs, "".join(b), f"{num} {en}")


def make_about(stats: dict) -> str:
    H = 316
    defs = [sky_grad("noon", "aboutSky")]
    c1_d, c1_b = volumetric_cloud(535, 316, 465, 195, seed=201, palette="noon", light_side=1.0, drift=10, dur=48)
    c2_d, c2_b = volumetric_cloud(-75, 330, 335, 110, seed=202, palette="noon", light_side=1.0, drift=-8, dur=54, opacity=0.88)
    defs += [c1_d, c2_d]

    b = [
        f'<rect width="{W}" height="{H}" fill="url(#aboutSky)"/>',
        crepuscular_rays(892, 54, [(135, 6), (156, 5), (176, 4.5), (112, 4)], length=430, opacity=0.34),
        c2_b,
        c1_b,
        anamorphic_flare(892, 54, size=74, beam_w=240, ghosts=False, op=0.78),
        sakura_petals(12, W, H, seed=209, scale_mult=0.85),
        light_motes(14, W, H, seed=211, y_min=0.15),
        # Left main frosted-glass dossier panel
        glass_panel(28, 28, 566, 260, r=16, op=0.68, accent=GOLD),
        txt(56, 68, "自己紹介", 24, GOLD, MINCHO, weight=600, spacing=5),
        txt(196, 64, "ABOUT ME  ·  PROFILE CARD", 10, CYAN, weight=700, spacing=3.5),
        '<line x1="56" y1="84" x2="566" y2="84" stroke="#ffffff" stroke-opacity="0.22" stroke-width="0.9"/>',
    ]

    rows = [
        ("名前", "NAME", "Nishant"),
        ("現在", "NOW", "Learning Android development (Kotlin & Compose)"),
        ("好き", "LOVES", "Linux, dotfiles & Omarchy desktop theming"),
        ("基地", "BASE", "Arch Linux  +  Hyprland  +  Quickshell"),
        ("夢", "GOAL", "Building calm, beautiful open-source tools"),
    ]
    for i, (jp, en, val) in enumerate(rows):
        y = 118 + i * 36
        b += [
            txt(56, y, jp, 14, PINK, MINCHO, weight=600),
            txt(106, y - 0.5, en, 10, MUTED, weight=700, spacing=1.8),
            txt(172, y, val, 14.5, TEXT, weight=500),
        ]
        if i < len(rows) - 1:
            b.append(f'<line x1="56" y1="{y + 13}" x2="566" y2="{y + 13}" stroke="#ffffff" stroke-opacity="0.11" stroke-width="0.8"/>')

    # Right side: atmospheric floating quote badge + 3 luminous glass stat cards
    b += [
        glass_panel(616, 28, 316, 132, r=16, op=0.68, ticks=True, accent=PINK),
        txt(640, 62, "“Every sky looks different", 16, CREAM, SERIF, weight=400, extra='font-style="italic"'),
        txt(640, 86, " from the rooftop you stand on.”", 16, CREAM, SERIF, weight=400, extra='font-style="italic"'),
        '<line x1="640" y1="104" x2="720" y2="104" stroke="#ffa6c8" stroke-opacity="0.6" stroke-width="1"/>',
        txt(640, 128, "JOINED  " + str(stats.get("joined_year", "2025")), 10.5, GOLD, MONO, weight=600, spacing=1.8),
        txt(908, 128, f'{stats.get("followers", 0)} followers', 11, SOFT, anchor="end", weight=500),
    ]

    nums = [
        (stats["total_stars"], "STARS", "星", GOLD),
        (stats["total_commits"], "COMMITS", "記録", CYAN),
        (stats["repos_count"], "REPOS", "作品", PINK),
    ]
    for i, (val, en, jp, acc) in enumerate(nums):
        x = 616 + i * 109
        b += [
            glass_panel(x, 178, 98, 110, r=14, op=0.66, ticks=False, accent=acc),
            txt(x + 49, 224, val, 30, TEXT, SERIF, "middle", 400),
            txt(x + 49, 248, en, 9.5, SOFT, anchor="middle", weight=700, spacing=2),
            txt(x + 49, 270, jp, 12, acc, MINCHO, "middle", 600),
        ]

    return svg_doc(H, "".join(defs), "".join(b), "About Nishant")


def tech_icon(key: str, cx: float, cy: float, color: str) -> str:
    """Crisp minimalist vector icons for each tool & language."""
    icons = {
        "Arch Linux": (
            f'<path d="M{cx},{cy - 13} L{cx + 12},{cy + 11} Q{cx + 6},{cy + 7} {cx + 3},{cy + 10} '
            f'Q{cx},{cy + 1} {cx - 3},{cy + 10} Q{cx - 6},{cy + 7} {cx - 12},{cy + 11}Z" fill="{color}"/>'
        ),
        "Hyprland": (
            f'<path d="M{cx - 10},{cy - 10} Q{cx - 12},{cy + 4} {cx - 2},{cy + 11} Q{cx - 6},{cy + 2} {cx - 2},{cy - 5}Z" fill="{color}"/>'
            f'<path d="M{cx + 10},{cy - 10} Q{cx + 12},{cy + 4} {cx + 2},{cy + 11} Q{cx + 6},{cy + 2} {cx + 2},{cy - 5}Z" fill="{color}" opacity="0.72"/>'
        ),
        "Omarchy": (
            f'<circle cx="{cx}" cy="{cy}" r="11" fill="none" stroke="{color}" stroke-width="2.4"/>'
            f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{color}"/>'
            f'<path d="M{cx},{cy - 14} V{cy - 11} M{cx},{cy + 11} V{cy + 14} M{cx - 14},{cy} H{cx - 11} M{cx + 11},{cy} H{cx + 14}" stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>'
        ),
        "Neovim": (
            f'<path d="M{cx - 10},{cy - 10} L{cx - 4},{cy - 12} L{cx - 4},{cy + 12} L{cx - 10},{cy + 8}Z" fill="{color}" opacity="0.75"/>'
            f'<path d="M{cx + 10},{cy - 10} L{cx + 4},{cy - 12} L{cx + 4},{cy + 12} L{cx + 10},{cy + 8}Z" fill="{color}" opacity="0.9"/>'
            f'<path d="M{cx - 10},{cy - 10} L{cx + 10},{cy + 8} L{cx + 4},{cy + 12} L{cx - 10},{cy - 2}Z" fill="#ffffff" opacity="0.88"/>'
        ),
        "Shell": (
            f'<rect x="{cx - 13}" y="{cy - 10}" width="26" height="20" rx="4" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<path d="M{cx - 7},{cy - 4} L{cx - 2},{cy} L{cx - 7},{cy + 4}" stroke="{color}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<line x1="{cx + 1}" y1="{cy + 4}" x2="{cx + 8}" y2="{cy + 4}" stroke="{color}" stroke-width="2" stroke-linecap="round"/>'
        ),
        "Kitty": (
            f'<path d="M{cx - 10},{cy + 8} L{cx - 10},{cy - 3} L{cx - 5},{cy - 11} L{cx - 1},{cy - 4} H{cx + 1} '
            f'L{cx + 5},{cy - 11} L{cx + 10},{cy - 3} L{cx + 10},{cy + 8} Q{cx},{cy + 13} {cx - 10},{cy + 8}Z" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>'
            f'<circle cx="{cx - 4}" cy="{cy + 1}" r="1.4" fill="{color}"/>'
            f'<circle cx="{cx + 4}" cy="{cy + 1}" r="1.4" fill="{color}"/>'
        ),
        "TypeScript": (
            f'<rect x="{cx - 12}" y="{cy - 11}" width="24" height="22" rx="4" fill="{color}" fill-opacity="0.22" stroke="{color}" stroke-width="2"/>'
            + txt(cx, cy + 5, "TS", 12, color, SANS, "middle", 800, -0.5)
        ),
        "QML": (
            f'<rect x="{cx - 11}" y="{cy - 10}" width="22" height="20" rx="4" fill="none" stroke="{color}" stroke-width="2"/>'
            f'<rect x="{cx - 7}" y="{cy - 6}" width="7" height="6" rx="1.2" fill="{color}"/>'
            f'<rect x="{cx + 2}" y="{cy - 6}" width="5" height="12" rx="1.2" fill="{color}" opacity="0.65"/>'
            f'<rect x="{cx - 7}" y="{cy + 2}" width="7" height="4" rx="1.2" fill="{color}" opacity="0.45"/>'
        ),
        "Kotlin": (
            f'<polygon points="{cx - 10},{cy - 10} {cx + 10},{cy - 10} {cx},{cy} {cx + 10},{cy + 10} {cx - 10},{cy + 10}" fill="{color}"/>'
        ),
        "Python": (
            f'<path d="M{cx - 10},{cy - 2} C{cx - 10},{-10 + cy} {cx - 6},{cy - 11} {cx},{cy - 11} C{cx + 5},{cy - 11} {cx + 5},{cy - 6} {cx + 5},{cy - 2} H{cx - 4} V{cy + 1} H{cx - 10}Z" fill="{color}"/>'
            f'<path d="M{cx + 10},{cy + 2} C{cx + 10},{cy + 10} {cx + 6},{cy + 11} {cx},{cy + 11} C{cx - 5},{cy + 11} {cx - 5},{cy + 6} {cx - 5},{cy + 2} H{cx + 4} V{cy - 1} H{cx + 10}Z" fill="#ffe4a1"/>'
            f'<circle cx="{cx - 3.5}" cy="{cy - 7}" r="1.2" fill="#0b1030"/>'
            f'<circle cx="{cx + 3.5}" cy="{cy + 7}" r="1.2" fill="#0b1030"/>'
        ),
        "Rust": (
            f'<circle cx="{cx}" cy="{cy}" r="10.5" fill="none" stroke="{color}" stroke-width="2.4" stroke-dasharray="4 2.4"/>'
            f'<circle cx="{cx}" cy="{cy}" r="4.8" fill="none" stroke="{color}" stroke-width="2"/>'
        ),
        "Lua": (
            f'<circle cx="{cx - 1}" cy="{cy + 1}" r="10" fill="none" stroke="{color}" stroke-width="2.2"/>'
            f'<circle cx="{cx + 2}" cy="{cy - 2}" r="3.2" fill="{color}"/>'
            f'<circle cx="{cx + 9.5}" cy="{cy - 9.5}" r="2.6" fill="#fff4d6"/>'
        ),
    }
    return f'<g filter="url(#glowIcon)">{icons.get(key, f"<circle cx={cx} cy={cy} r=7 fill={color}/>")}</g>'


def make_loadout() -> str:
    H = 264
    defs = [sky_grad("wisteria", "loadSky")]
    c1_d, c1_b = volumetric_cloud(640, 276, 380, 105, seed=301, palette="wisteria", light_side=-1.0, drift=9, dur=50, opacity=0.55)
    c2_d, c2_b = volumetric_cloud(-60, 282, 340, 96, seed=302, palette="wisteria", light_side=1.0, drift=-8, dur=44, opacity=0.52)
    defs += [c1_d, c2_d]

    b = [
        f'<rect width="{W}" height="{H}" fill="url(#loadSky)"/>',
        starfield(62, W, 180, seed=309),
        # Delicate crescent moon in upper-right wisteria sky
        '<circle cx="904" cy="40" r="34" fill="url(#moonGlow)" opacity="0.45"/>'
        '<path d="M908,26 A14,14 0 1,0 918,46 A11,11 0 1,1 908,26Z" fill="#fff7e6" opacity="0.92"/>',
        c2_b,
        c1_b,
        sakura_petals(10, W, H, seed=312, scale_mult=0.8),
    ]

    rows = [
        ("毎日の道具", "DAILY RIG", ["Arch Linux", "Hyprland", "Omarchy", "Neovim", "Shell", "Kitty"]),
        ("開発の言葉", "TECH STACK", ["TypeScript", "QML", "Kotlin", "Python", "Rust", "Lua"]),
    ]
    pal = [CYAN, PINK, GOLD, PEACH, "#9ef2bf", VIOLET]
    for r_idx, (jp, en, items) in enumerate(rows):
        y = 30 + r_idx * 112
        b += [
            f'<rect x="18" y="{y + 18}" width="112" height="60" rx="12" fill="#0c1033" fill-opacity="0.34"/>',
            txt(74, y + 42, jp, 15, GOLD, MINCHO, "middle", 600, 1, extra='filter="url(#textShadow)"'),
            txt(74, y + 61, en, 9.5, CREAM, anchor="middle", weight=700, spacing=2.2, opacity=0.92),
            f'<line x1="46" y1="{y + 70}" x2="102" y2="{y + 70}" stroke="{PINK}" stroke-opacity="0.65" stroke-width="1"/>',
        ]
        for i, label in enumerate(items):
            x = 142 + i * 133
            col = pal[(i + r_idx * 3) % len(pal)]
            beg = (i + r_idx * 2) * 0.45
            b.append(
                f'<g><animateTransform attributeName="transform" type="translate" '
                f'values="0,0;0,-4;0,0" dur="4.4s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
                + glass_panel(x, y, 121, 90, r=14, op=0.60, ticks=False, accent=col)
                + f'<circle cx="{x + 60.5}" cy="{y + 34}" r="22" fill="{col}" opacity="0.12" filter="url(#softBlur)"/>'
                + tech_icon(label, x + 60.5, y + 34, col)
                + txt(x + 60.5, y + 73, label, 12.5, TEXT, anchor="middle", weight=600)
                + "</g>"
            )

    return svg_doc(H, "".join(defs), "".join(b), "Daily rig and tech stack")


QUESTS = {
    "coppernight": ("omarchy-coppernight-theme", "copper", "黄昏", "Copper Night", "OLED copper & mauve Omarchy rice"),
    "macchiato":   ("omarchy-macchiato-core-theme", "dawn", "朝焼け", "Macchiato Core", "Solid Catppuccin Macchiato theme"),
    "lavender":    ("omarchy-lavender-theme", "wisteria", "藤色", "Lavender", "Unified purple dark Omarchy theme"),
    "ronin":       ("omarchy-midnight-ronin", "night", "月夜", "Midnight Ronin", "A dark samurai theme for late nights"),
    "metaclean":   ("MetaClean", "rain", "雨上がり", "MetaClean", "Offline Android metadata remover"),
    "eyecare":     ("omarchy-eyecare", "noon", "青空", "Omarchy Eyecare", "20-20-20 break reminder for Hyprland"),
}


def make_quest(key: str, stats: dict) -> str:
    repo, mood, jp, title, desc = QUESTS[key]
    info = next((r for r in stats.get("featured", []) if r["name"] == repo), {})
    w, H = 470, 206
    defs = [sky_grad(mood, f"qSky_{key}")]
    b = [f'<rect width="{w}" height="{H}" fill="url(#qSky_{key})"/>']

    accent = GOLD
    if mood == "copper":
        accent = PEACH
        cd, cb = volumetric_cloud(200, 178, 290, 96, seed=401, palette="copper", light_side=1.0, drift=8, dur=42)
        defs.append(cd)
        b += [
            crepuscular_rays(392, 92, [(-155, 6), (-132, 5), (-106, 4.5)], length=320, opacity=0.45),
            anamorphic_flare(392, 82, size=62, beam_w=220, ghosts=True, op=0.80),
            cb,
            # Shinjuku skyline silhouette with amber lights
            '<path d="M0,168 V142 H24 V154 H42 V132 H70 V148 H95 V124 H118 V152 H150 V168 '
            'M300,168 V138 H326 V120 H348 V144 H378 V130 H402 V150 H438 V134 H470 V168Z" fill="#181236"/>',
        ]
        rr = random.Random(409)
        for _ in range(28):
            bx = rr.choice([rr.randint(4, 140), rr.randint(306, 460)])
            by = rr.randint(136, 165)
            b.append(f'<rect x="{bx}" y="{by}" width="2.8" height="3.2" fill="{GOLD}" opacity="{rr.uniform(0.45, 0.95):.2f}"/>')

    elif mood == "dawn":
        accent = GOLD
        cd, cb = volumetric_cloud(230, 186, 270, 92, seed=402, palette="dawn", light_side=1.0, drift=-7, dur=46)
        defs.append(cd)
        b += [
            crepuscular_rays(380, 110, [(-145, 6), (-120, 5), (-95, 4)], length=300, opacity=0.42),
            anamorphic_flare(382, 94, size=60, beam_w=200, ghosts=False, op=0.78),
            cb,
            '<path d="M0,176 Q110,148 220,168 T470,152 V206 H0Z" fill="#2c2454"/>',
        ]

    elif mood == "wisteria":
        accent = PINK
        cd, cb = volumetric_cloud(215, 192, 280, 94, seed=403, palette="wisteria", light_side=-1.0, drift=6, dur=48)
        defs.append(cd)
        b += [
            starfield(28, w, 90, seed=412),
            cb,
            '<path d="M0,176 Q150,148 310,170 T470,158 V206 H0Z" fill="#241952"/>',
            torii_gate(396, 160, scale=0.82, color="#19103b"),
            sakura_petals(9, w, H, seed=414, scale_mult=0.75),
        ]

    elif mood == "night":
        accent = CYAN
        cd, cb = volumetric_cloud(180, 184, 240, 62, seed=404, palette="night", light_side=1.0, drift=7, dur=50, opacity=0.72)
        defs.append(cd)
        b += [
            starfield(58, w, 128, seed=421, milky_way=True),
            shooting_star(90, 22, dur=9.5, begin=1.8, length=92, angle=20),
            '<circle cx="404" cy="54" r="56" fill="url(#moonGlow)" opacity="0.72"/>'
            '<clipPath id="roninMoon"><circle cx="404" cy="54" r="21"/></clipPath>'
            '<circle cx="404" cy="54" r="21" fill="#f7f9ff"/>'
            '<g clip-path="url(#roninMoon)" opacity="0.16" fill="#7089bd">'
            '<circle cx="395" cy="48" r="5.5"/><circle cx="412" cy="60" r="4"/><circle cx="401" cy="63" r="3"/></g>',
            cb,
            '<path d="M0,178 Q125,148 250,172 T470,160 V206 H0Z" fill="#0b143b"/>',
            # Subtle moon shimmer on water
            '<rect x="382" y="182" width="44" height="1.5" fill="#d9ecff" opacity="0.65"/>'
            '<rect x="368" y="188" width="72" height="1.3" fill="#8be4ff" opacity="0.45"/>',
        ]

    elif mood == "rain":
        accent = "#9ef2de"
        # Bokeh park streetlights behind rain-streaked glass
        for bx, by, br, bg in (
            (370, 56, 30, "lampBokeh"),
            (418, 72, 22, "cyanBokeh"),
            (332, 86, 18, "pinkBokeh"),
            (288, 52, 16, "lampBokeh"),
            (448, 44, 15, "cyanBokeh"),
        ):
            b.append(f'<circle cx="{bx}" cy="{by}" r="{br}" fill="url(#{bg})" opacity="0.58"/>')
        # Soft park tree silhouettes
        b.append('<path d="M0,172 Q90,140 180,162 T360,152 T470,164 V206 H0Z" fill="#0f2533" opacity="0.88"/>')
        # Animated slanted Makoto Shinkai rain streaks (visible in both static previews & live SVG!)
        r = random.Random(430)
        for _ in range(84):
            rx = r.uniform(-20, w + 50)
            ry = r.uniform(-20, H - 20)
            dur = r.uniform(0.75, 1.35)
            beg = r.uniform(0, dur)
            ln = r.uniform(14, 30)
            op_r = r.uniform(0.24, 0.62)
            sw_r = r.uniform(0.7, 1.35)
            b.append(
                f'<line x1="{rx:.1f}" y1="{ry:.1f}" x2="{rx - ln * 0.28:.1f}" y2="{ry + ln:.1f}" '
                f'stroke="#e6f9ff" stroke-opacity="{op_r:.2f}" stroke-width="{sw_r:.1f}" stroke-linecap="round">'
                f'<animateTransform attributeName="transform" type="translate" '
                f'values="0,0;-32,115;-32,115" keyTimes="0;0.99;1" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="{op_r:.2f};{op_r * 0.35:.2f};{op_r:.2f}" dur="{dur:.2f}s" begin="-{beg:.2f}s" repeatCount="indefinite"/></line>'
            )
        # Soft glistening raindrops on glass edge
        for _ in range(18):
            dx = r.uniform(18, w - 18)
            dy = r.uniform(12, 86)
            dr = r.uniform(1.4, 3.0)
            b.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{dr:.1f}" fill="#e8fbff" opacity="0.28"/>'
                     f'<circle cx="{dx - dr * 0.3:.1f}" cy="{dy - dr * 0.3:.1f}" r="{dr * 0.35:.1f}" fill="#ffffff" opacity="0.65"/>')

    else:  # noon / eyecare
        accent = CYAN
        cd, cb = volumetric_cloud(245, 198, 280, 128, seed=406, palette="noon", light_side=1.0, drift=8, dur=42)
        defs.append(cd)
        b += [
            cb,
            anamorphic_flare(406, 48, size=56, beam_w=190, ghosts=True, op=0.80),
            # Distant lush green-blue hillside silhouette
            '<path d="M0,178 Q120,154 250,172 T470,162 V206 H0Z" fill="#17447a"/>',
            light_motes(9, w, H, seed=441, y_min=0.18),
        ]

    # Top-left Japanese mood tag with soft readability scrim
    b += [
        f'<rect x="14" y="14" width="{len(jp) * 26 + 22}" height="38" rx="10" fill="#070c29" fill-opacity="0.34"/>',
        txt(25, 41, jp, 21, TEXT, MINCHO, weight=600, spacing=4, extra='filter="url(#textShadow)"'),
    ]

    # Frosted glass lower-third card
    b += [
        glass_panel(14, 82, w - 28, 108, r=14, op=0.70, ticks=True, accent=accent),
        txt(32, 118, title, 22, TEXT, SERIF, weight=400),
        txt(32, 142, desc, 12.8, SOFT, weight=400),
    ]

    # Meta row with crisp language pill + stars + forks
    lang = info.get("lang", "")
    mx = 32
    if lang:
        pw = max(54, len(lang) * 8 + 20)
        b += [
            f'<rect x="{mx}" y="156" width="{pw}" height="21" rx="10.5" fill="{accent}" fill-opacity="0.18" stroke="{accent}" stroke-opacity="0.55" stroke-width="0.9"/>',
            txt(mx + pw / 2, 170, lang, 10.5, accent, MONO, "middle", 700),
        ]
        mx += pw + 14
    if info.get("stars"):
        b.append(txt(mx, 170.5, f'★  {info["stars"]}', 12, GOLD, SANS, weight=600))
        mx += 68
    if info.get("forks"):
        b.append(txt(mx, 170.5, f'⑂  {info["forks"]}', 12, SOFT, SANS, weight=500))

    # Subtle open-link chevron on bottom-right
    b.append(txt(w - 30, 170, "↗", 14, accent, SANS, "end", 700, opacity=0.88))

    return svg_doc(H, "".join(defs), "".join(b), f"{title}: {desc}", w=w)


MORE_PROJECTS = [
    ("repforge", "RepForge", "Kotlin", "copper", PEACH, "Offline 100 Push-Ups Challenge Android app (Compose + Room)"),
    ("sentinel", "omarchy-sentinel", "QML", "night", CYAN, "Antivirus for Omarchy — ClamAV, VirusTotal v3 & 0600 vault"),
    ("typing", "omarchy-typing-academy", "QML", "wisteria", PINK, "Local touch-typing tutor with adaptive drills & live map"),
    ("tidy", "omarchy-tidy", "QML", "rain", "#9ef2de", "BleachBit-style cleaner for caches, logs & leftovers"),
    ("browser", "omarchy-browser-support", "Shell", "noon", CYAN, "Install, remove & switch browsers from Super+Space"),
    ("vega", "vega-desktop", "TypeScript", "dawn", GOLD, "MPV-powered desktop media app (Tauri + React)"),
    ("radius", "omarchy-radius-theme", "Shell", "twilight", VIOLET, "Dusk city-lights inspired, blur-heavy rounded theme"),
    ("cherry", "omarchy-cherry-noir-theme", "CSS", "cherry", "#ff8fa8", "Deep noir Omarchy theme with cherry accents"),
]


def make_mini(slug: str, name: str, lang: str, mood: str, accent: str, summary: str) -> str:
    w, H = 470, 96
    defs = sky_grad(mood, f"mSky_{slug}", x1=0, y1=0, x2=1, y2=1)
    seed = sum(ord(c) for c in slug)
    b = [
        f'<rect width="{w}" height="{H}" fill="url(#mSky_{slug})"/>',
        starfield(18, w, H, seed=seed),
        # Subtle twilight mountain ridge silhouette along lower edge
        f'<path d="M0,78 Q120,56 260,72 T470,62 V96 H0Z" fill="{INK}" opacity="0.52"/>',
        # Frosted inner card surface
        glass_panel(8, 8, w - 16, H - 16, r=12, op=0.66, ticks=False, accent=accent),
        # Title
        txt(24, 38, name, 15.5, TEXT, SERIF, weight=400),
        # Summary
        txt(24, 62, summary, 11.4, SOFT, SANS, weight=400, opacity=0.95),
    ]
    # Language pill in upper-right
    pw = max(48, len(lang) * 7.2 + 18)
    px = w - 24 - pw
    b += [
        f'<rect x="{px:.1f}" y="22" width="{pw:.1f}" height="20" rx="10" fill="{accent}" fill-opacity="0.18" stroke="{accent}" stroke-opacity="0.55" stroke-width="0.9"/>',
        txt(px + pw / 2, 35.5, lang, 10, accent, MONO, "middle", 700),
        txt(w - 24, 64, "↗", 13, accent, SANS, "end", 700, opacity=0.8),
    ]
    return svg_doc(H, defs, "".join(b), f"{name} ({lang}): {summary}", w=w, radius=13)


def make_stats(stats: dict) -> str:
    H = 382
    defs = [sky_grad("night", "statSky")]
    b = [
        f'<rect width="{W}" height="{H}" fill="url(#statSky)"/>',
        starfield(90, W, 150, seed=601, milky_way=True),
        shooting_star(660, 20, dur=11, begin=2.8, length=120, angle=20),
        # Soft distant twilight horizon peaks behind cards
        '<path d="M0,336 Q180,294 370,326 T760,308 T960,322 V382 H0Z" fill="#0d1a4a" opacity="0.65"/>',
        light_motes(14, W, H, seed=612, y_min=0.12),
        # Top header
        txt(30, 42, "星空の足跡", 22, GOLD, MINCHO, weight=600, spacing=4, extra='filter="url(#textShadow)"'),
        txt(172, 39, "CONTRIBUTION SKY", 10, CYAN, SANS, weight=700, spacing=3.2),
        txt(930, 40, f'{stats["total_contributions"]} contributions in the last year', 13, CREAM, SANS, "end", 600),
    ]

    # Contribution heatmap glass panel
    weeks = stats.get("contrib_weeks", [])[-53:]
    flat = [n for w in weeks for n in w]
    peak = max(flat) if flat else 0
    active_days = sum(1 for n in flat if n > 0)

    b.append(glass_panel(22, 62, 916, 174, r=16, op=0.68, ticks=True, accent=CYAN))

    pal = ["#171e4b", "#2a4796", "#4689d9", "#8bd8ff", "#fff0ba"]
    step = 16.4
    x0 = 480 - (len(weeks) * step - 3.6) / 2
    for i, week in enumerate(weeks):
        for j, n in enumerate(week):
            lv = 0 if n == 0 else 1 if n < 3 else 2 if n < 7 else 3 if n < 15 else 4
            tx = x0 + i * step
            ty = 82 + j * step
            if lv == 4:
                b.append(f'<rect x="{tx - 1.5:.1f}" y="{ty - 1.5:.1f}" width="16" height="16" rx="4.5" fill="#ffe599" opacity="0.30" filter="url(#softBlur)"/>')
            b.append(f'<rect x="{tx:.1f}" y="{ty:.1f}" width="13" height="13" rx="3.8" fill="{pal[lv]}"/>')

    # Bottom footer bar inside heatmap card: quick stats + legend
    b += [
        txt(46, 218, f"Active days: {active_days}   ·   Peak day: {peak} contributions", 11.2, SOFT, SANS, weight=500),
        txt(786, 218, "Less", 10, MUTED, SANS, "end", 600),
    ]
    for li, lc in enumerate(pal):
        b.append(f'<rect x="{794 + li * 16}" y="208.5" width="12" height="12" rx="3" fill="{lc}"/>')
    b.append(txt(880, 218, "More", 10, MUTED, SANS, "start", 600))

    # Language breakdown glass panel
    b += [
        glass_panel(22, 250, 916, 110, r=16, op=0.70, ticks=True, accent=PINK),
        '<clipPath id="langBar"><rect x="46" y="272" width="868" height="12" rx="6"/></clipPath>',
    ]
    langs = stats.get("top_langs", [])
    total = sum(l["pct"] for l in langs) or 1.0
    tints = [PINK, CYAN, GOLD, PEACH, "#9ef2bf", VIOLET, "#9fb0dc"]

    bar_rects = []
    x = 46.0
    for i, l in enumerate(langs):
        lw = 868.0 * l["pct"] / total
        bar_rects.append(f'<rect x="{x:.1f}" y="272" width="{lw + 0.5:.1f}" height="12" fill="{tints[i % len(tints)]}"/>')
        x += lw
    b.append(f'<g clip-path="url(#langBar)">{"".join(bar_rects)}'
             '<rect x="46" y="272" width="868" height="4" fill="#ffffff" opacity="0.22"/></g>')

    for i, l in enumerate(langs):
        lx = 46 + (i % 4) * 220
        ly = 314 + (i // 4) * 26
        tc = tints[i % len(tints)]
        b += [
            f'<circle cx="{lx + 6}" cy="{ly - 4}" r="7" fill="{tc}" opacity="0.28"/>',
            f'<circle cx="{lx + 6}" cy="{ly - 4}" r="4.2" fill="{tc}"/>',
            txt(lx + 18, ly, l["name"], 13, TEXT, SANS, weight=600),
            txt(lx + 128, ly, f'{l["pct"]}%', 12, MUTED, MONO, weight=600),
        ]

    return svg_doc(H, "".join(defs), "".join(b), "Contribution sky and languages")


def make_footer(stats: dict) -> str:
    H = 290
    defs = [
        sky_grad("twilight", "footSky"),
        '<linearGradient id="footWater" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0.00" stop-color="#f2a296" stop-opacity="0.55"/>'
        '<stop offset="0.20" stop-color="#4e58a8"/>'
        '<stop offset="0.60" stop-color="#192566"/>'
        '<stop offset="1.00" stop-color="#070c2b"/></linearGradient>',
    ]
    c1_d, c1_b = volumetric_cloud(110, 198, 280, 92, seed=701, palette="twilight", light_side=1.0, drift=8, dur=52, opacity=0.72)
    c2_d, c2_b = volumetric_cloud(650, 198, 290, 96, seed=702, palette="twilight", light_side=-1.0, drift=-8, dur=48, opacity=0.72)
    defs += [c1_d, c2_d]

    b = [
        f'<rect width="{W}" height="{H}" fill="url(#footSky)"/>',
        starfield(110, W, 170, seed=710, milky_way=True),
        shooting_star(190, 32, dur=10, begin=0.6, length=120, angle=19),
        shooting_star(700, 44, dur=13, begin=5.2, length=110, angle=24),
        crepuscular_rays(480, 204, [(-132, 6), (-110, 5), (-90, 6), (-70, 5), (-48, 6)], length=310, opacity=0.38),
        c1_b,
        c2_b,
        anamorphic_flare(480, 204, size=94, beam_w=420, ghosts=True, op=0.86),
        # Mirror mountains
        '<path d="M0,192 Q155,134 315,186 L480,206 L645,184 Q805,130 960,180 V208 H0Z" fill="#171b50"/>',
        '<path d="M0,204 Q140,178 275,204 L480,208 L685,204 Q820,176 960,200 V208 H0Z" fill="#0d1138"/>',
        # Calm twilight lake reflecting the sky & sunset
        f'<rect x="0" y="206" width="{W}" height="84" fill="url(#footWater)"/>',
        # Inverted faint mountain reflection
        '<path d="M0,218 Q155,260 315,216 L480,206 L645,218 Q805,262 960,224 V206 H0Z" fill="#0c133d" opacity="0.46"/>',
    ]
    # Shimmering animated water reflection glints radiating down from horizon sun
    r = random.Random(715)
    for _ in range(58):
        y = r.uniform(210, 286)
        x = 480 + r.uniform(-1, 1) * (24 + (y - 206) * 4.6)
        lw = r.uniform(10, 60)
        col = r.choice([CREAM, GOLD, PEACH, PINK, CYAN])
        dur = r.uniform(2.2, 5.4)
        b.append(
            f'<rect x="{x - lw / 2:.1f}" y="{y:.1f}" width="{lw:.1f}" height="1.5" rx="0.8" fill="{col}" opacity="0.65">'
            f'<animate attributeName="opacity" values="0.14;0.88;0.14" dur="{dur:.1f}s" begin="-{r.uniform(0, dur):.1f}s" repeatCount="indefinite"/></rect>'
        )

    b += [
        sakura_petals(12, W, H, seed=720, scale_mult=0.85),
        light_motes(14, W, H, seed=721, y_min=0.18),
        # Farewell cinema title
        '<ellipse cx="480" cy="108" rx="220" ry="62" fill="#070c2e" opacity="0.30" filter="url(#bigBlur)"/>',
        txt(480, 92, "ま た ね", 48, TEXT, MINCHO, "middle", 500, 14, extra='filter="url(#textShadow)"'),
        txt(480, 128, "Thanks for visiting. See you under the same sky.", 15, CREAM, SERIF, "middle", 400, 0.5, extra='font-style="italic" filter="url(#textShadow)"'),
        # Subtle glass URL pill
        '<rect x="336" y="144" width="288" height="28" rx="14" fill="#090e2b" fill-opacity="0.52" stroke="url(#glassEdge)" stroke-width="0.9"/>',
        txt(480, 162, "github.com/" + stats["login"], 11.5, GOLD, MONO, "middle", 600, 0.6),
    ]
    return svg_doc(H, "".join(defs), "".join(b), "Thanks for visiting — See you under the same sky")


def main() -> int:
    stats = json.loads((ROOT / "data" / "profile_stats.json").read_text(encoding="utf-8"))
    ASSETS.mkdir(exist_ok=True)
    # Remove stale mini SVGs only if regenerating cleanly
    out: dict[str, str] = {
        "hero-banner": make_hero(stats),
        "about": make_about(stats),
        "loadout": make_loadout(),
        "stats-hud": make_stats(stats),
        "footer": make_footer(stats),
    }
    for name, num, jp, en, acc in (
        ("sheet", "01", "はじめまして", "Nice to meet you", PINK),
        ("loadout", "02", "道具箱", "Toolbox", CYAN),
        ("quests", "03", "代表作", "Featured works", GOLD),
        ("sidequests", "04", "小さな物語", "More projects", VIOLET),
        ("stats", "05", "足跡", "Footprints", PEACH),
    ):
        out[f"divider-{name}"] = make_divider(num, jp, en, acc)
    for key in QUESTS:
        out[f"quest-{key}"] = make_quest(key, stats)
    for slug, name, lang, mood, acc, summary in MORE_PROJECTS:
        out[f"mini-{slug}"] = make_mini(slug, name, lang, mood, acc, summary)

    for name, svg in out.items():
        (ASSETS / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(f"Wrote {len(out)} Makoto Shinkai SVG assets")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
