#!/usr/bin/env python3
"""Original twilight-sky artwork (animated SVG) for Nishant's GitHub profile.

Standard library only. Numbers come from data/profile_stats.json.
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

MINCHO = "'Hiragino Mincho ProN','Yu Mincho','Noto Serif CJK JP','Noto Serif JP',serif"
SERIF = "Georgia,'Times New Roman','Noto Serif',serif"
SANS = "ui-sans-serif,'Segoe UI','Noto Sans','Helvetica Neue',Arial,sans-serif"

INK, NIGHT, TEXT, SOFT = "#0d1033", "#171c4d", "#fdf8ff", "#c9d4ff"
PINK, PEACH, GOLD, CYAN = "#ffa6c9", "#ffb38a", "#ffe3a3", "#8fe3ff"

SKIES = {
    "twilight": ["#0b1354", "#2a4bb5", "#7a78d6", "#f193b0", "#ffc98f"],
    "noon": ["#0a4fc4", "#1f7ae0", "#4aa8f0", "#93d3f7", "#dff5ff"],
    "dawn": ["#25306f", "#6a6cc0", "#c58fc8", "#ffab9d", "#ffe0a8"],
    "wisteria": ["#1c1552", "#4a3a99", "#8468c4", "#c795d6", "#f6c3d8"],
    "night": ["#050828", "#0d1756", "#1c3584", "#3566ae", "#78b5d6"],
    "rain": ["#1b2b4c", "#344f76", "#53779c", "#83a8bd", "#bcd6da"],
    "gold": ["#24346f", "#6d5c9f", "#d37b85", "#ffa766", "#ffe29a"],
}


def esc(s):
    return html.escape(str(s), quote=True)


def text(x, y, s, size, fill=TEXT, font=SANS, anchor="start", weight=400, spacing=0, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{spacing}" text-anchor="{anchor}" fill="{fill}" {extra}>{esc(s)}</text>')


def sky(name, gid="sky"):
    stops = "".join(f'<stop offset="{i / 4}" stop-color="{c}"/>' for i, c in enumerate(SKIES[name]))
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>'


COMMON = (
    '<radialGradient id="glow"><stop offset="0" stop-color="#fff" stop-opacity="1"/>'
    '<stop offset=".25" stop-color="#fff0c8" stop-opacity=".75"/>'
    '<stop offset="1" stop-color="#ffb38a" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="cloud" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff8ee"/>'
    '<stop offset=".55" stop-color="#ffc3c6"/><stop offset="1" stop-color="#8d78c2"/></linearGradient>'
    '<linearGradient id="streak"><stop offset="0" stop-color="#8fe3ff" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#fff"/></linearGradient>'
)


def doc(h, defs, body, title, w=W, radius=18):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{esc(title)}"><title>{esc(title)}</title><defs>{COMMON}{defs}'
            f'<clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath></defs>'
            f'<g clip-path="url(#frame)">{body}</g></svg>\n')


def stars(n, w, h, seed, y0=0):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        d = r.uniform(2.2, 5.5)
        out.append(f'<circle cx="{r.uniform(0, w):.0f}" cy="{r.uniform(y0, h):.0f}" r="{r.uniform(.5, 1.5):.1f}" fill="#fff">'
                   f'<animate attributeName="opacity" values=".2;1;.2" dur="{d:.1f}s" begin="-{r.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


def cloud(x, base, width, height, seed, opacity=1.0, drift=14):
    """A towering summer cloud built from overlapping puffs with a flat base."""
    r = random.Random(seed)
    puffs = []
    for i in range(34):
        t = r.random()
        px = x + t * width
        dome = math.sin(math.pi * t) ** 1.3
        rad = width * r.uniform(.055, .12) * (.55 + dome)
        py = base - r.uniform(0, 1) * height * dome - rad * .35
        puffs.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{rad:.0f}"/>')
    cid = f"c{seed}"
    return (f'<g opacity="{opacity}"><animateTransform attributeName="transform" type="translate" '
            f'values="0,0;{drift},0;0,0" dur="38s" repeatCount="indefinite"/>'
            f'<clipPath id="{cid}">{"".join(puffs)}</clipPath>'
            f'<rect x="{x - width * .3:.0f}" y="{base - height - width * .25:.0f}" width="{width * 1.6:.0f}" '
            f'height="{height + width * .25:.0f}" fill="url(#cloud)" clip-path="url(#{cid})"/></g>')


def flare(x, y, size=90):
    ghosts = "".join(
        f'<circle cx="{x - d * 1.9:.0f}" cy="{y + d:.0f}" r="{rad}" fill="{c}" opacity=".16"/>'
        for d, rad, c in ((38, 9, CYAN), (68, 18, PINK), (112, 6, GOLD)))
    return (f'<circle cx="{x}" cy="{y}" r="{size}" fill="url(#glow)">'
            f'<animate attributeName="opacity" values=".75;1;.75" dur="5s" repeatCount="indefinite"/></circle>'
            f'<path d="M{x - size * 2},{y} L{x},{y - 1.6} L{x + size * 2},{y} L{x},{y + 1.6}Z" fill="#fff" opacity=".55"/>{ghosts}')


def shooting_star(x, y, dur=9, begin=0):
    return (f'<g transform="translate({x},{y}) rotate(22)"><g opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;330,0;330,0" keyTimes="0;.22;1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;.06;.22;1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
            f'<rect x="-120" y="-1.1" width="120" height="2.2" fill="url(#streak)"/><circle r="2.6" fill="#fff"/></g></g>')


def petals(n, w, h, seed):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        x, d, s = r.uniform(-60, w), r.uniform(8, 16), r.uniform(.6, 1.25)
        b = -r.uniform(0, d)
        out.append(
            f'<g><animateMotion path="M{x:.0f},-20 q70,{h * .35:.0f} 40,{h * .6:.0f} t110,{h * .55:.0f}" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/>'
            f'<path transform="scale({s:.2f})" d="M0,-7 C6,-6 7,3 1.5,7 L0,4.5 L-1.5,7 C-7,3 -6,-6 0,-7Z" fill="#ffc4da" opacity=".92">'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{r.uniform(3, 6):.1f}s" additive="sum" repeatCount="indefinite"/></path></g>')
    return "".join(out)


def pole(x, base, top):
    return (f'<g stroke="{INK}" fill="none"><path d="M{x},{base}V{top}" stroke-width="5"/>'
            f'<path d="M{x - 26},{top + 10}H{x + 26}M{x - 19},{top + 25}H{x + 19}" stroke-width="3"/></g>')


def wires(points):
    out = []
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        for dx, dy, sag in ((-24, 10, 20), (24, 10, 26), (0, 25, 23)):
            out.append(f'<path d="M{x1 + dx},{y1 + dy} Q{(x1 + x2) / 2 + dx},{max(y1, y2) + dy + sag} {x2 + dx},{y2 + dy}"/>')
    return f'<g stroke="{INK}" stroke-width="1.1" fill="none" opacity=".85">{"".join(out)}</g>'


def make_hero(stats):
    H = 430
    b = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>', stars(70, W, 150, 1), shooting_star(520, 34, 10, 1),
         flare(706, 298, 120), cloud(590, 345, 390, 160, 11), cloud(-70, 345, 330, 110, 12, .9, -12),
         cloud(300, 352, 280, 55, 13, .8)]
    # distant mountains and town
    b.append(f'<path d="M0,330 L130,292 L250,327 L390,300 L540,336 L720,318 L850,292 L960,315 V430 H0Z" fill="#4d4b99" opacity=".9"/>')
    r = random.Random(5)
    x = 0
    while x < W:
        bw, bh = r.randint(22, 54), r.randint(16, 46)
        b.append(f'<rect x="{x}" y="{362 - bh}" width="{bw}" height="{bh + 8}" fill="{NIGHT}"/>')
        for wy in range(368 - bh, 358, 11):
            for wx in range(x + 5, x + bw - 6, 10):
                if r.random() < .28:
                    b.append(f'<rect x="{wx}" y="{wy}" width="4" height="5" fill="{GOLD}"/>')
        x += bw + r.randint(1, 8)
    # local train with lit windows
    cars = []
    for c in range(3):
        ox = c * 134
        cars.append(f'<rect x="{ox}" y="338" width="128" height="34" rx="6" fill="#e9ecff"/>'
                    f'<rect x="{ox}" y="362" width="128" height="4" fill="#ff8a5c"/>'
                    + "".join(f'<rect x="{ox + 10 + i * 19}" y="345" width="13" height="13" rx="2" fill="{GOLD}"/>' for i in range(6)))
    b.append(f'<g transform="translate(560,0)"><animateTransform attributeName="transform" type="translate" values="1000,0;-440,0;-440,0" keyTimes="0;.6;1" dur="20s" begin="-8s" repeatCount="indefinite"/>{"".join(cars)}</g>')
    b.append(f'<path d="M0,373H960V430H0Z" fill="{INK}"/><path d="M0,375H960" stroke="{PEACH}" stroke-opacity=".55"/>')
    b.append(wires([(-60, 150), (108, 176), (850, 128), (1020, 170)]))
    b.append(pole(108, 430, 176) + pole(850, 430, 128))
    # railway crossing signal
    b.append(f'<g><path d="M905,430V300" stroke="{INK}" stroke-width="6"/>'
             f'<path d="M885,290L925,318M925,290L885,318" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/>')
    for i, cx in enumerate((891, 919)):
        b.append(f'<circle cx="{cx}" cy="338" r="9" fill="#ff3b4e" stroke="{INK}" stroke-width="3">'
                 f'<animate attributeName="opacity" values="1;.2;1" dur="1.2s" begin="{i * .6}s" repeatCount="indefinite"/></circle>')
    b.append("</g>" + petals(22, W, H, 3))
    halo = 'style="paint-order:stroke" stroke="#14185a" stroke-opacity=".35" stroke-width="5"'
    b += [text(480, 82, "空の向こうへ、コードを。", 19, GOLD, MINCHO, "middle", 600, 6, halo),
          text(480, 158, "NISHANT", 72, TEXT, SERIF, "middle", 400, 16, halo),
          text(480, 196, "ニ シ ャ ン ト", 18, TEXT, MINCHO, "middle", 600, 6, halo),
          text(480, 232, "Student  ·  Linux ricer  ·  Omarchy theme maker  ·  Android learner", 15, TEXT, SANS, "middle", 600, .5, halo),
          text(480, 413, "Beyond the sky, one commit at a time", 13, SOFT, SERIF, "middle", 400, 2, 'font-style="italic"')]
    return doc(H, sky("twilight"), "".join(b), "Nishant: an evening sky over a railway town")


def make_divider(jp, en):
    H = 62
    b = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>', stars(28, W, H, len(en)), shooting_star(60, 8, 11, 2),
         text(480, 31, jp, 22, TEXT, MINCHO, "middle", 600, 8),
         text(480, 50, en.upper(), 10, CYAN, SANS, "middle", 700, 5)]
    for x1, x2 in ((150, 340), (620, 810)):
        b.append(f'<path d="M{x1},31 L{(x1 + x2) / 2},29.8 L{x2},31 L{(x1 + x2) / 2},32.2Z" fill="{PINK}" opacity=".8"/>')
    return doc(H, sky("night"), "".join(b), en)


def panel(x, y, w, h, op=.62):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{INK}" fill-opacity="{op}" stroke="#fff" stroke-opacity=".28"/>'


def make_about(stats):
    H = 300
    b = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>', flare(850, 74, 70), cloud(560, 300, 420, 150, 21),
         cloud(-60, 320, 300, 90, 22, .8), petals(10, W, H, 8), panel(30, 28, 560, 244),
         text(58, 66, "自己紹介", 24, GOLD, MINCHO, weight=600, spacing=4),
         text(190, 65, "ABOUT ME", 11, CYAN, weight=700, spacing=4)]
    rows = [("名前", "Name", "Nishant"), ("今", "Now", "Learning Android development"),
            ("愛", "Loves", "Linux, dotfiles and Omarchy theming"), ("基地", "Base", "Arch Linux + Hyprland"),
            ("夢", "Making", "Small, beautiful open-source tools")]
    for i, (jp, en, val) in enumerate(rows):
        y = 106 + i * 34
        b += [text(58, y, jp, 14, PINK, MINCHO, weight=600), text(104, y, en, 12, SOFT, weight=600),
              text(186, y, val, 15, TEXT, weight=500),
              f'<path d="M58,{y + 12}H562" stroke="#fff" stroke-opacity=".12"/>']
    nums = [(stats["total_stars"], "stars", "星"), (stats["total_commits"], "commits", "記録"), (stats["repos_count"], "repos", "作品")]
    for i, (n, en, jp) in enumerate(nums):
        x = 612 + i * 110
        b += [panel(x, 184, 98, 88), text(x + 49, 220, n, 28, TEXT, SERIF, "middle"),
              text(x + 49, 242, en, 11, SOFT, anchor="middle", weight=600),
              text(x + 49, 261, jp, 11, GOLD, MINCHO, "middle")]
    return doc(H, sky("noon"), "".join(b), "About Nishant")


def make_loadout():
    H = 236
    b = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>', stars(40, W, H, 9),
         cloud(640, 260, 340, 80, 31, .45), cloud(-40, 262, 300, 70, 32, .4)]
    rows = [("毎日の道具", "DAILY RIG", ["Arch Linux", "Hyprland", "Omarchy", "Neovim", "Shell", "Kitty"]),
            ("開発の言葉", "TECH STACK", ["TypeScript", "QML", "Kotlin", "Python", "Rust", "Lua"])]
    marks = [CYAN, PINK, GOLD, PEACH, "#b9f5c8", "#d2bdff"]
    for r, (jp, en, items) in enumerate(rows):
        y = 26 + r * 104
        b += [text(70, y + 38, jp, 15, GOLD, MINCHO, "middle", 600, 1),
              text(70, y + 58, en, 9.5, TEXT, anchor="middle", weight=700, spacing=2)]
        for i, label in enumerate(items):
            x = 140 + i * 134
            c = marks[(i + r * 2) % 6]
            b.append(f'<g><animateTransform attributeName="transform" type="translate" values="0,0;0,-4;0,0" dur="4s" begin="-{(i + r) * .55:.2f}s" repeatCount="indefinite"/>'
                     + panel(x, y, 122, 80, .5)
                     + f'<circle cx="{x + 61}" cy="{y + 29}" r="15" fill="url(#glow)"/><circle cx="{x + 61}" cy="{y + 29}" r="6" fill="{c}"/>'
                     + text(x + 61, y + 65, label, 13, TEXT, anchor="middle", weight=700) + "</g>")
    return doc(H, sky("wisteria"), "".join(b), "Daily rig and tech stack")


QUESTS = {
    "coppernight": ("omarchy-coppernight-theme", "gold", "黄昏", "Copper Night", "OLED copper and mauve Omarchy rice"),
    "macchiato": ("omarchy-macchiato-core-theme", "dawn", "朝焼け", "Macchiato Core", "Solid Catppuccin Macchiato theme"),
    "lavender": ("omarchy-lavender-theme", "wisteria", "藤色", "Lavender", "Unified purple dark Omarchy theme"),
    "ronin": ("omarchy-midnight-ronin", "night", "月夜", "Midnight Ronin", "A dark theme for late nights"),
    "metaclean": ("MetaClean", "rain", "雨上がり", "MetaClean", "Offline Android metadata remover"),
    "eyecare": ("omarchy-eyecare", "noon", "青空", "Omarchy Eyecare", "20-20-20 break reminder for Hyprland"),
}


def make_quest(key, stats):
    repo, mood, jp, title, desc = QUESTS[key]
    info = next((r for r in stats.get("featured", []) if r["name"] == repo), {})
    w, H = 470, 190
    b = [f'<rect width="{w}" height="{H}" fill="url(#sky)"/>']
    if mood == "night":
        b += [stars(45, w, 110, 41), '<circle cx="405" cy="48" r="46" fill="url(#glow)" opacity=".5"/><circle cx="405" cy="48" r="20" fill="#f4f7ff"/>', shooting_star(120, 14, 8)]
    elif mood == "rain":
        r = random.Random(4)
        for _ in range(60):
            x, d = r.uniform(0, w + 40), r.uniform(.7, 1.3)
            b.append(f'<path d="M{x:.0f},-20l-5,16" stroke="#e5f6ff" stroke-opacity=".5"><animateTransform attributeName="transform" type="translate" from="0,0" to="-70,220" dur="{d:.2f}s" begin="-{r.uniform(0, d):.2f}s" repeatCount="indefinite"/></path>')
    else:
        b += [flare(398, 52, 48), cloud(240, 196, 250, 80, 50 + len(key), .9, 9)]
        if mood in ("dawn", "wisteria"):
            b.append(petals(7, w, H, len(key)))
    b += [f'<path d="M0,176 Q120,158 240,172 T470,166 V190 H0Z" fill="{INK}"/>', panel(14, 76, w - 28, 98, .72),
          text(22, 40, jp, 24, TEXT, MINCHO, weight=600, spacing=4, extra='style="paint-order:stroke" stroke="#14185a" stroke-opacity=".4" stroke-width="4"'),
          text(32, 108, title, 21, TEXT, SERIF), text(32, 131, desc, 13, SOFT)]
    meta = [info.get("lang", "")]
    if info.get("stars"):
        meta.append(f'★ {info["stars"]}')
    if info.get("forks"):
        meta.append(f'{info["forks"]} fork' + ("s" if info["forks"] != 1 else ""))
    b.append(text(32, 158, "  ·  ".join(m for m in meta if m), 12.5, GOLD, weight=700))
    return doc(H, sky(mood), "".join(b), f"{title}: {desc}", w=w)


def make_stats(stats):
    H = 340
    b = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>', stars(60, W, 70, 6), shooting_star(620, 10, 12, 3),
         panel(22, 58, 916, 150, .7),
         text(30, 38, "星空の足跡", 22, GOLD, MINCHO, weight=600, spacing=3),
         text(930, 37, f'{stats["total_contributions"]} contributions in the last year', 13, TEXT, anchor="end", weight=600)]
    weeks = stats.get("contrib_weeks", [])[-53:]
    pal = ["#242b63", "#3c5cb0", "#5fa8e6", "#a8e6ff", "#fff4c2"]
    step = 16.8
    x0 = 480 - (len(weeks) * step - 3.8) / 2
    for i, week in enumerate(weeks):
        for j, n in enumerate(week):
            lv = 0 if n == 0 else 1 if n < 3 else 2 if n < 7 else 3 if n < 15 else 4
            b.append(f'<rect x="{x0 + i * step:.1f}" y="{74 + j * step:.1f}" width="13" height="13" rx="4" fill="{pal[lv]}"/>')
    b.append(panel(22, 222, 916, 100, .72))
    langs = stats.get("top_langs", [])
    total = sum(l["pct"] for l in langs) or 1
    tints = [PINK, CYAN, GOLD, PEACH, "#b9f5c8", "#d2bdff", "#aab4d8"]
    x = 46.0
    for i, l in enumerate(langs):
        lw = 868 * l["pct"] / total
        b.append(f'<rect x="{x:.1f}" y="242" width="{lw:.1f}" height="10" fill="{tints[i % 7]}"/>')
        x += lw
        lx, ly = 46 + (i % 4) * 220, 278 + (i // 4) * 26
        b += [f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{tints[i % 7]}"/>',
              text(lx + 18, ly, f'{l["name"]}  {l["pct"]}%', 13, TEXT, weight=600)]
    return doc(H, sky("night"), "".join(b), "Contribution sky and languages")


def make_footer(stats):
    H = 260
    b = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>', stars(110, W, 165, 77), shooting_star(170, 26, 8),
         flare(480, 205, 80)]
    b.append('<path d="M0,196 L170,160 L330,198 L480,208 L640,192 L800,152 L960,184 V260 H0Z" fill="#161b52"/>')
    b.append('<rect y="208" width="960" height="52" fill="#24306f"/>')
    r = random.Random(2)
    for i in range(46):
        y = r.uniform(212, 256)
        x = 480 + r.uniform(-1, 1) * (30 + (y - 208) * 5)
        lw = r.uniform(12, 56)
        b.append(f'<rect x="{x - lw / 2:.0f}" y="{y:.0f}" width="{lw:.0f}" height="1.6" fill="{r.choice([GOLD, PEACH, CYAN])}">'
                 f'<animate attributeName="opacity" values=".15;.85;.15" dur="{r.uniform(2, 5):.1f}s" repeatCount="indefinite"/></rect>')
    b += [petals(9, W, H, 90), text(480, 92, "またね", 48, TEXT, MINCHO, "middle", 600, 14),
          text(480, 126, "Thanks for visiting. See you under the same sky.", 15, SOFT, SERIF, "middle", extra='font-style="italic"'),
          text(480, 153, "github.com/" + stats["login"], 12, GOLD, anchor="middle", weight=600, spacing=1)]
    return doc(H, sky("twilight"), "".join(b), "See you again")


def main():
    stats = json.loads((ROOT / "data" / "profile_stats.json").read_text(encoding="utf-8"))
    ASSETS.mkdir(exist_ok=True)
    out = {"hero-banner": make_hero(stats), "about": make_about(stats), "loadout": make_loadout(),
           "stats-hud": make_stats(stats), "footer": make_footer(stats)}
    for name, jp, en in (("sheet", "はじめまして", "Nice to meet you"), ("loadout", "道具箱", "Toolbox"),
                         ("quests", "代表作", "Featured works"), ("sidequests", "小さな物語", "More projects"),
                         ("stats", "足跡", "Footprints")):
        out[f"divider-{name}"] = make_divider(jp, en)
    for key in QUESTS:
        out[f"quest-{key}"] = make_quest(key, stats)
    for name, svg in out.items():
        (ASSETS / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(f"Wrote {len(out)} assets")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
