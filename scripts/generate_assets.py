#!/usr/bin/env python3
"""Dual-theme (dark/light) Omarchy/Hyprland rice + Bento SVG generator.

Standard library only. Reads live metrics from data/profile_stats.json and writes:
  - assets/hero-{dark,light}.svg           (Omarchy Waybar + Hyprland hero banner)
  - assets/neofetch-{dark,light}.svg       (Kitty / fastfetch terminal card)
  - assets/bento-<key>-{dark,light}.svg    (6 flagship Bento project cards)
  - assets/stats-{dark,light}.svg          (Contribution heatmap + language bar)
"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

SANS = "ui-sans-serif,-apple-system,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "'Maple Mono NF CN',ui-monospace,'SFMono-Regular',Menlo,Consolas,monospace"

THEMES = {
    "dark": {
# Real Omarchy / Copper Night colors on dark; crisp paper slate on light
        "bg": "#0b0b12",
        "card": "#11111b",
        "bar": "#181825",
        "border": "#313244",
        "divider": "#26273a",
        "text": "#cad3f5",
        "muted": "#939ab7",
        "subtle": "#6e738d",
        "key": "#fab387",       # Copper Night accent
        "user": "#c6a0f6",      # Copper Night mauve
        "host": "#8bd5ca",      # Copper Night cyan
        "ok": "#a6da95",
        "red": "#ed8796",
        "dot_r": "#ed8796",
        "dot_y": "#eed49f",
        "dot_g": "#a6da95",
        "heat": ["#181825", "#2d325a", "#4f569c", "#8aadf4", "#fab387"],
        "heat_stroke": "#26273a",
        "swatches": ["#fab387", "#eed49f", "#a6da95", "#8bd5ca", "#8aadf4", "#c6a0f6", "#ed8796", "#6e738d"],
        "lang_colors": {
            "Kotlin": "#c6a0f6",
            "TypeScript": "#8aadf4",
            "QML": "#a6da95",
            "Shell": "#fab387",
            "Python": "#8bd5ca",
            "CSS": "#ed8796",
            "Lua": "#7dc4e4",
            "Other": "#6e738d",
        },
    },
    "light": {
        "bg": "#f6f8fa",
        "card": "#ffffff",
        "bar": "#f0f3f7",
        "border": "#d0d7de",
        "divider": "#e8ecef",
        "text": "#1f2328",
        "muted": "#59636e",
        "subtle": "#818b98",
        "key": "#bc4c00",
        "user": "#6639ba",
        "host": "#0969da",
        "ok": "#1a7f37",
        "red": "#cf222e",
        "dot_r": "#ff5f56",
        "dot_y": "#ffbd2e",
        "dot_g": "#27c93f",
        "heat": ["#eff2f5", "#c6dcfa", "#7ab3f2", "#2f81f7", "#e07a5f"],
        "heat_stroke": "#e1e6eb",
        "swatches": ["#bc4c00", "#9a6700", "#1a7f37", "#0969da", "#1f6feb", "#6639ba", "#bf3989", "#59636e"],
        "lang_colors": {
            "Kotlin": "#7c3aed",
            "TypeScript": "#2563eb",
            "QML": "#059669",
            "Shell": "#d97706",
            "Python": "#0284c7",
            "CSS": "#db2777",
            "Lua": "#0969da",
            "Other": "#64748b",
        },
    },
}

# 6 featured Bento cards — themes include real palette strips!
BENTO_CARDS = [
    {
        "key": "coppernight",
        "repo": "omarchy-coppernight-theme",
        "title": "omarchy-coppernight-theme",
        "desc": "OLED copper and mauve rice for Omarchy,",
        "desc2": "Hyprland, Waybar & Hyprlock.",
        "palette": ["#11111b", "#fab387", "#c6a0f6", "#ed8796"],
    },
    {
        "key": "macchiato",
        "repo": "omarchy-macchiato-core-theme",
        "title": "omarchy-macchiato-core-theme",
        "desc": "Crisp, solid-state Catppuccin Macchiato",
        "desc2": "theme tuned for Omarchy Linux.",
        "palette": ["#24273a", "#c6a0f6", "#8aadf4", "#eed49f"],
    },
    {
        "key": "lavender",
        "repo": "omarchy-lavender-theme",
        "title": "omarchy-lavender-theme",
        "desc": "Unified purple dark Omarchy theme built",
        "desc2": "for calm, distraction-free sessions.",
        "palette": ["#11111b", "#cba6f7", "#89b4fa", "#94e2d5"],
    },
    {
        "key": "ronin",
        "repo": "omarchy-midnight-ronin",
        "title": "omarchy-midnight-ronin",
        "desc": "Minimal dark late-night theme with high",
        "desc2": "contrast and crisp editorial accents.",
        "palette": ["#0d111a", "#3d5a80", "#e0fbfc", "#ee6c4d"],
    },
    {
        "key": "metaclean",
        "repo": "MetaClean",
        "title": "MetaClean",
        "desc": "Offline forensic photo & video metadata",
        "desc2": "remover for Android (zero network).",
        "pill": "0 INTERNET",
    },
    {
        "key": "eyecare",
        "repo": "omarchy-eyecare",
        "title": "omarchy-eyecare",
        "desc": "Native 20-20-20 screen break reminder",
        "desc2": "built for Hyprland & Quickshell.",
        "pill": "20-20-20",
    },
]


def esc(val: object) -> str:
    return html.escape(str(val), quote=True)


def text(
    x: float,
    y: float,
    s: object,
    size: float,
    fill: str,
    font: str = SANS,
    anchor: str = "start",
    weight: int = 400,
    spacing: float = 0,
) -> str:
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" '
        f'font-weight="{weight}" text-anchor="{anchor}" fill="{fill}"{sp}>{esc(s)}</text>'
    )


def omarchy_mark(x: float, y: float, size: float, grad_id: str) -> str:
    """Crisp vector reconstruction of the iconic geometric Omarchy emblem."""
    # Exact grid based on ~/.config/omarchy/branding/about.txt (27x26 proportion -> square)
    u = size / 27.0
    # Outer square frame with exact top-center & bottom-center notch cutouts and interior L-bars
    rects = [
        # Top border
        (0, 0, 27, 2),
        # Left border
        (0, 0, 2, 26),
        # Right border
        (25, 0, 2, 26),
        # Bottom-left & bottom-right border segments (gap in bottom center)
        (0, 24, 14.5, 2),
        (17, 24, 10, 2),
        # Center vertical stem top
        (12.5, 0, 2, 6),
        # Upper horizontal inner bar
        (4, 4, 10.5, 2),
        (19, 4, 4, 2),
        # Inner left vertical & notch
        (4, 4, 2, 18),
        (0, 12, 6, 2),
        # Inner right vertical
        (21, 4, 2, 18),
        # Lower horizontal inner bar
        (4, 20, 19, 2),
        # Lower center vertical stem
        (12.5, 20, 2, 6),
    ]
    bars = "".join(
        f'<rect x="{x + rx * u:.2f}" y="{y + ry * u:.2f}" width="{rw * u:.2f}" height="{rh * u:.2f}"/>'
        for rx, ry, rw, rh in rects
    )
    return f'<g fill="url(#{grad_id})">{bars}</g>'


def build_hero(stats: dict, mode: str) -> str:
    """Authentic Omarchy Waybar + Hyprland tiled hero banner (dual-theme)."""
    t = THEMES[mode]
    W, H = 900, 294

    # Subtle dot-grid pattern inside main tiled window
    defs = (
        f'<defs>'
        f'<pattern id="dotGrid_{mode}" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<circle cx="11" cy="11" r="0.9" fill="{t["subtle"]}" opacity="0.24"/></pattern>'
        f'<linearGradient id="omBorder_{mode}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{t["key"]}"/>'
        f'<stop offset="0.52" stop-color="{t["user"]}"/>'
        f'<stop offset="1" stop-color="{t["host"]}"/></linearGradient>'
        f'<linearGradient id="omEmblem_{mode}" gradientUnits="userSpaceOnUse" x1="82" y1="98" x2="220" y2="236">'
        f'<stop offset="0" stop-color="{t["key"]}"/>'
        f'<stop offset="0.55" stop-color="{t["user"]}"/>'
        f'<stop offset="1" stop-color="{t["host"]}"/></linearGradient>'
        f'<radialGradient id="omGlow_{mode}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{t["key"]}" stop-opacity="0.24"/>'
        f'<stop offset="0.55" stop-color="{t["user"]}" stop-opacity="0.09"/>'
        f'<stop offset="1" stop-color="{t["user"]}" stop-opacity="0"/></radialGradient>'
        f'</defs>'
    )

    p = [
        defs,
        # Outer desktop backdrop
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>',
        # Authentic Omarchy top Waybar strip
        f'<rect x="14" y="12" width="{W - 28}" height="32" rx="8" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="0.9"/>',
    ]

    # Waybar left: Hyprland workspaces
    ws_x = 26
    for ws in range(1, 6):
        if ws == 1:
            p.append(f'<rect x="{ws_x}" y="19" width="26" height="18" rx="5" fill="{t["key"]}"/>')
            p.append(text(ws_x + 13, 31.5, str(ws), 10.5, t["bg"] if mode == "dark" else "#ffffff", MONO, "middle", 700))
            ws_x += 34
        else:
            p.append(text(ws_x + 7, 31.5, str(ws), 10.5, t["subtle"], MONO, "middle", 500))
            ws_x += 20
    p.append(f'<line x1="{ws_x + 4}" y1="21" x2="{ws_x + 4}" y2="35" stroke="{t["divider"]}" stroke-width="1"/>')
    p.append(text(ws_x + 14, 31.5, "hyprland · wayland", 10.2, t["muted"], MONO, "start", 500))

    # Waybar center: clean title
    p.append(text(W / 2, 31.5, "nishant@omarchy", 11, t["text"], MONO, "middle", 600))

    # Waybar right: active theme pill + subtle status dots
    p.append(f'<circle cx="{W - 146}" cy="28" r="3.8" fill="{t["key"]}"/>')
    p.append(text(W - 137, 31.5, "copper-night", 10.2, t["muted"], MONO, "start", 500))
    p.append(f'<circle cx="{W - 56}" cy="28" r="3.5" fill="{t["ok"]}"/>')
    p.append(text(W - 47, 31.5, "LIVE", 9.8, t["ok"], MONO, "start", 700, 0.5))

    # Main Hyprland tiled active window (Copper -> Mauve active border!)
    wx, wy, ww, wh = 14, 54, W - 28, H - 68
    p += [
        f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="12" fill="{t["card"]}"/>',
        f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="12" fill="url(#dotGrid_{mode})"/>',
        f'<circle cx="152" cy="{wy + wh / 2:.1f}" r="118" fill="url(#omGlow_{mode})"/>',
        f'<rect x="{wx + 0.75}" y="{wy + 0.75}" width="{ww - 1.5}" height="{wh - 1.5}" rx="11.5" fill="none" stroke="url(#omBorder_{mode})" stroke-width="1.6"/>',
        # Crisp corner window coordinates badge in bottom-right
        text(wx + ww - 22, wy + wh - 18, "SUPER+SPACE", 9.8, t["subtle"], MONO, "end", 500, 0.8),
        # Left: iconic Omarchy geometric emblem
        omarchy_mark(82, wy + 44, 138, f"omEmblem_{mode}"),
        # Subtle vertical separator
        f'<line x1="258" y1="{wy + 34}" x2="258" y2="{wy + wh - 34}" stroke="{t["divider"]}" stroke-width="1"/>',
    ]

    # Right: bold Omarchy typography + blinking terminal block cursor + live KPI chips
    tx = 290
    p += [
        # Eyebrow pill
        f'<rect x="{tx}" y="{wy + 34}" width="214" height="22" rx="11" fill="{t["bar"]}" stroke="{t["border"]}" stroke-width="0.9"/>',
        f'<circle cx="{tx + 12}" cy="{wy + 45}" r="3.2" fill="{t["key"]}"/>',
        text(tx + 22, wy + 48.5, "ARCH  ·  OMARCHY  ·  KOTLIN", 9.5, t["muted"], MONO, "start", 600, 0.8),
        # Main wordmark + animated cursor block
        text(tx - 2, wy + 109, "NISHANT", 52, t["text"], SANS, "start", 800, 5),
        f'<rect x="{tx + 296}" y="{wy + 73}" width="14" height="38" rx="2" fill="{t["key"]}">'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.49;0.5;1" dur="1.1s" repeatCount="indefinite"/></rect>',
        # Tagline
        text(tx, wy + 137, "Linux ricer  ·  Omarchy theme maker  ·  Android learner", 13.5, t["muted"], SANS, "start", 400),
    ]

    # Compact live KPI chips row
    chips = [
        (f'★ {stats["total_stars"]}', "stars", t["key"]),
        (f'● {stats["total_commits"]}', "commits", t["user"]),
        (f'▣ {stats["repos_count"]}', "repos", t["host"]),
        (f'↗ {stats["total_contributions"]}', "contribs/yr", t["ok"]),
    ]
    cx = tx
    cy = wy + 157
    for val, lbl, col in chips:
        content = f"{val} {lbl}"
        cw = len(content) * 6.9 + 20
        p.append(f'<rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="24" rx="6" fill="{t["bar"]}" stroke="{t["border"]}" stroke-width="0.9"/>')
        p.append(text(cx + 10, cy + 15.8, val, 10.6, col, MONO, "start", 600))
        p.append(text(cx + 10 + len(val) * 6.8 + 6, cy + 15.8, lbl, 10.2, t["muted"], MONO, "start", 400))
        cx += cw + 8

    # Subtle bottom-left prompt line
    p.append(text(tx, wy + wh - 18, "❯ building calm, zero-bloat open-source tools", 10.5, t["subtle"], MONO, "start", 400))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="Nishant — Omarchy / Hyprland desktop hero ({mode} theme)">'
        f'<title>Nishant — Omarchy</title>'
        f'{"".join(p)}</svg>\n'
    )


def build_neofetch(stats: dict, mode: str) -> str:
    """Authentic Kitty/Hyprland fastfetch terminal card using live GitHub stats."""
    t = THEMES[mode]
    W, H = 900, 318
    p = [
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>',
        # Terminal top bar
        f'<path d="M1,12 Q1,1 12,1 H{W - 12} Q{W - 1},1 {W - 1},12 V38 H1 Z" fill="{t["bar"]}"/>',
        f'<line x1="1" y1="38" x2="{W - 1}" y2="38" stroke="{t["divider"]}" stroke-width="1"/>',
        # Subtle macOS/Kitty dots
        f'<circle cx="22" cy="19.5" r="5" fill="{t["dot_r"]}" opacity="0.88"/>',
        f'<circle cx="38" cy="19.5" r="5" fill="{t["dot_y"]}" opacity="0.88"/>',
        f'<circle cx="54" cy="19.5" r="5" fill="{t["dot_g"]}" opacity="0.88"/>',
        text(W / 2, 23.5, "nishant@omarchy: ~  —  kitty", 11.5, t["muted"], MONO, "middle", 500),
        text(W - 22, 23.5, "Hyprland", 10.5, t["subtle"], MONO, "end", 500),
        # Prompt line
        text(28, 66, "❯", 13, t["ok"], MONO, weight=700),
        text(45, 66, "fastfetch", 12.5, t["text"], MONO, weight=500),
        text(122, 66, "--theme copper-night", 12, t["subtle"], MONO, weight=400),
        # Subtle vertical divider between Arch emblem and system info
        f'<line x1="258" y1="90" x2="258" y2="290" stroke="{t["divider"]}" stroke-width="1"/>',
    ]

    # Left panel: crisp geometric Arch/Omarchy emblem + subtle caption
    cx, cy = 140, 174
    p += [
        f'<defs>'
        f'<linearGradient id="archGrad_{mode}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{t["host"]}"/>'
        f'<stop offset="0.55" stop-color="{t["user"]}"/>'
        f'<stop offset="1" stop-color="{t["key"]}"/></linearGradient></defs>',
        # Outer thin ring accent (subtle Omarchy homage)
        f'<circle cx="{cx}" cy="{cy}" r="66" fill="none" stroke="{t["divider"]}" stroke-width="1.2" stroke-dasharray="4 4"/>',
        f'<circle cx="{cx}" cy="{cy}" r="54" fill="{t["bar"]}" stroke="{t["border"]}" stroke-width="1"/>',
        # Crisp Arch Linux triangle glyph
        f'<path d="M{cx},{cy - 30} '
        f'C{cx - 4},{cy - 18} {cx - 10},{cy - 6} {cx - 15},{cy + 4} '
        f'C{cx - 10},{cy + 1} {cx - 6},{cy - 2} {cx - 4},{cy + 0} '
        f'C{cx - 12},{cy + 7} {cx - 21},{cy + 19} {cx - 28},{cy + 28} '
        f'C{cx - 16},{cy + 21} {cx - 8},{cy + 17} {cx - 5},{cy + 16} '
        f'C{cx - 6},{cy + 7} {cx - 3},{cy + 3} {cx},{cy + 3} '
        f'C{cx + 3},{cy + 3} {cx + 6},{cy + 7} {cx + 5},{cy + 16} '
        f'C{cx + 8},{cy + 17} {cx + 16},{cy + 21} {cx + 28},{cy + 28} '
        f'C{cx + 18},{cy + 12} {cx + 7},{cy - 12} {cx},{cy - 30} Z" '
        f'fill="url(#archGrad_{mode})"/>',
        text(cx, 263, "ARCH · OMARCHY", 10.5, t["muted"], MONO, "middle", 600, 1.5),
        text(cx, 280, "student · ricer · dev", 10, t["subtle"], MONO, "middle", 400),
    ]

    # Right panel: clean fastfetch rows
    rx = 286
    p += [
        f'<text x="{rx}" y="102" font-family="{MONO}" font-size="13.5" font-weight="700">'
        f'<tspan fill="{t["user"]}">nishant</tspan>'
        f'<tspan fill="{t["subtle"]}">@</tspan>'
        f'<tspan fill="{t["host"]}">omarchy</tspan></text>',
        f'<line x1="{rx}" y1="112" x2="{W - 30}" y2="112" stroke="{t["divider"]}" stroke-width="1"/>',
    ]

    rows = [
        ("OS", "Arch Linux x86_64"),
        ("WM / DE", "Hyprland (Wayland) · Quickshell"),
        ("Terminal", "Kitty · Neovim · Zsh"),
        ("Learning", "Android — Kotlin, Jetpack Compose, Room"),
        ("Stack", "Kotlin · TypeScript · QML · Python · Rust · Lua"),
        ("GitHub", f'{stats["total_stars"]} stars · {stats["total_commits"]} commits · {stats["repos_count"]} repos'),
        ("Joined", f'{stats.get("joined_year", "2025")} · {stats["followers"]} followers · open source'),
    ]
    for i, (k, v) in enumerate(rows):
        ry = 136 + i * 22
        p.append(text(rx, ry, f"{k:<9}", 12, t["key"], MONO, weight=600))
        p.append(text(rx + 88, ry, v, 12, t["text"], MONO, weight=400))

    # Signature terminal palette swatch row at bottom
    for i, sw in enumerate(t["swatches"]):
        p.append(f'<rect x="{rx + i * 26}" y="280" width="18" height="10" rx="3" fill="{sw}"/>')
    p.append(text(W - 30, 289, f'{stats["total_contributions"]} contribs / yr', 10.5, t["subtle"], MONO, "end", 500))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="Nishant Hyprland/Omarchy fastfetch profile card ({mode} theme)">'
        f'<title>nishant@omarchy — fastfetch</title>'
        f'{"".join(p)}</svg>\n'
    )


def build_bento(card: dict, stats: dict, mode: str) -> str:
    """Clean, flat product-grade Bento project card."""
    t = THEMES[mode]
    W, H = 442, 132
    info = next((r for r in stats.get("featured", []) if r["name"] == card["repo"]), {})
    lang = info.get("lang", "")
    lang_col = t["lang_colors"].get(lang, t["muted"])
    stars = info.get("stars", 0)
    forks = info.get("forks", 0)

    p = [
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>',
        # Top subtle accent bar on left edge inside card
        f'<circle cx="26" cy="30" r="4.5" fill="{lang_col}"/>',
        text(39, 34, card["title"], 14, t["text"], SANS, weight=600),
        text(W - 22, 34, "↗", 13.5, t["subtle"], SANS, "end", 500),
        text(22, 60, card["desc"], 12.2, t["muted"], SANS, weight=400),
        text(22, 78, card["desc2"], 12.2, t["muted"], SANS, weight=400),
        f'<line x1="22" y1="94" x2="{W - 22}" y2="94" stroke="{t["divider"]}" stroke-width="0.9"/>',
    ]

    # Bottom-left metadata: language + stars + forks
    mx = 22.0
    if lang:
        p.append(text(mx, 115, lang, 11, t["muted"], MONO, weight=500))
        mx += len(lang) * 7.2 + 16
    if stars:
        p.append(text(mx, 115, f"★ {stars}", 11, t["key"], MONO, weight=500))
        mx += len(f"★ {stars}") * 7.2 + 16
    if forks:
        p.append(text(mx, 115, f"⑂ {forks}", 11, t["subtle"], MONO, weight=400))

    # Bottom-right signature element: real color palette strip OR crisp badge pill
    if "palette" in card:
        px = W - 22 - len(card["palette"]) * 18 + 4
        for i, col in enumerate(card["palette"]):
            p.append(
                f'<rect x="{px + i * 18:.1f}" y="104" width="14" height="12" rx="3" fill="{col}" stroke="{t["border"]}" stroke-width="0.7"/>'
            )
    elif "pill" in card:
        pw = len(card["pill"]) * 6.8 + 18
        px = W - 22 - pw
        p.append(f'<rect x="{px:.1f}" y="101" width="{pw:.1f}" height="19" rx="9.5" fill="{t["bar"]}" stroke="{t["border"]}" stroke-width="0.8"/>')
        p.append(text(px + pw / 2, 114, card["pill"], 9.5, t["muted"], MONO, "middle", 600, 0.5))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="{esc(card["title"])} ({esc(mode)} theme)">'
        f'<title>{esc(card["title"])}</title>'
        f'{"".join(p)}</svg>\n'
    )


def build_stats_svg(stats: dict, mode: str) -> str:
    t = THEMES[mode]
    W, H = 900, 304
    weeks = stats.get("contrib_weeks", [])[-53:]
    flat = [n for w in weeks for n in w]
    active_days = sum(1 for n in flat if n > 0)
    peak_day = max(flat) if flat else 0

    parts: list[str] = [
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>',
        text(28, 38, "Contribution Activity", 14.5, t["text"], weight=600),
        text(28, 56, f'{stats["total_contributions"]} contributions in the last year  ·  {active_days} active days  ·  peak {peak_day}/day', 11.5, t["muted"]),
    ]

    kpis = [
        (str(stats["total_stars"]), "Stars"),
        (str(stats["total_commits"]), "Commits"),
        (str(stats["repos_count"]), "Repos"),
        (str(stats["followers"]), "Followers"),
    ]
    for idx, (val, label) in enumerate(kpis):
        kx = W - 28 - (len(kpis) - 1 - idx) * 76
        parts.append(text(kx, 37, val, 16, t["text"], MONO, "end", 600))
        parts.append(text(kx, 53, label, 10.5, t["subtle"], SANS, "end", 500))

    parts.append(f'<line x1="28" y1="70" x2="{W - 28}" y2="70" stroke="{t["divider"]}" stroke-width="1"/>')

    cell = 12.2
    gap = 3.5
    step = cell + gap
    grid_w = len(weeks) * step - gap
    x0 = (W - grid_w) / 2
    y0 = 86

    for i, week in enumerate(weeks):
        for j, count in enumerate(week):
            lv = 0 if count == 0 else 1 if count < 3 else 2 if count < 7 else 3 if count < 15 else 4
            cx = x0 + i * step
            cy = y0 + j * step
            stroke = f' stroke="{t["heat_stroke"]}" stroke-width="0.6"' if lv == 0 else ""
            parts.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="3" fill="{t["heat"][lv]}"{stroke}/>'
            )

    ly = y0 + 7 * step + 10
    grid_right = x0 + grid_w
    parts.append(text(grid_right - 102, ly + 8.5, "Less", 10, t["subtle"], anchor="end", weight=500))
    for i, c in enumerate(t["heat"]):
        stroke = f' stroke="{t["heat_stroke"]}" stroke-width="0.6"' if i == 0 else ""
        parts.append(f'<rect x="{grid_right - 95 + i * 13:.1f}" y="{ly:.1f}" width="10" height="10" rx="2.5" fill="{c}"{stroke}/>')
    parts.append(text(grid_right, ly + 8.5, "More", 10, t["subtle"], anchor="end", weight=500))

    parts.append(f'<line x1="28" y1="220" x2="{W - 28}" y2="220" stroke="{t["divider"]}" stroke-width="1"/>')

    langs = stats.get("top_langs", [])
    total = sum(l["pct"] for l in langs) or 1.0
    bar_x, bar_y, bar_w, bar_h = 28, 236, W - 56, 8
    bar_segs = []
    cur_x = float(bar_x)
    fallback_palette = ["#a78bfa", "#60a5fa", "#6ee7b7", "#fbbf24", "#7dd3fc", "#f472b6", "#64748b"]
    for idx, l in enumerate(langs):
        col = t["lang_colors"].get(l["name"], fallback_palette[idx % len(fallback_palette)])
        seg_w = bar_w * l["pct"] / total
        bar_segs.append(f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w + 0.4:.1f}" height="{bar_h}" fill="{col}"/>')
        cur_x += seg_w

    parts.append(
        f'<defs><clipPath id="lb_{mode}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4"/></clipPath></defs>'
        f'<g clip-path="url(#lb_{mode})">{"".join(bar_segs)}</g>'
    )

    col_w = bar_w / max(1, len(langs))
    for idx, l in enumerate(langs):
        col = t["lang_colors"].get(l["name"], fallback_palette[idx % len(fallback_palette)])
        lx = bar_x + idx * col_w
        parts.append(f'<circle cx="{lx + 4.5:.1f}" cy="268.5" r="4" fill="{col}"/>')
        parts.append(text(lx + 13, 272.0, l["name"], 11.2, t["text"], weight=600))
        parts.append(text(lx + 13, 286.0, f'{l["pct"]}%', 10.2, t["muted"], MONO, weight=400))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="GitHub contribution activity and languages ({mode} theme)">'
        f'<title>Contribution Activity ({mode})</title>'
        f'{"".join(parts)}</svg>\n'
    )


def main() -> int:
    stats = json.loads((ROOT / "data" / "profile_stats.json").read_text(encoding="utf-8"))
    ASSETS.mkdir(exist_ok=True)
    count = 0
    for mode in ("dark", "light"):
        (ASSETS / f"hero-{mode}.svg").write_text(build_hero(stats, mode), encoding="utf-8")
        (ASSETS / f"neofetch-{mode}.svg").write_text(build_neofetch(stats, mode), encoding="utf-8")
        (ASSETS / f"stats-{mode}.svg").write_text(build_stats_svg(stats, mode), encoding="utf-8")
        count += 3
        for card in BENTO_CARDS:
            (ASSETS / f'bento-{card["key"]}-{mode}.svg').write_text(build_bento(card, stats, mode), encoding="utf-8")
            count += 1
    print(f"Wrote {count} dual-theme SVGs (hero + fastfetch + 6 Bento cards + stats)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
