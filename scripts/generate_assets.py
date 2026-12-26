#!/usr/bin/env python3
"""Minimalist dual-theme (dark/light) GitHub profile stats SVG generator.

Standard library only. Reads live metrics from data/profile_stats.json and writes:
  - assets/stats-dark.svg
  - assets/stats-light.svg

The hand-crafted / AI-generated anime artwork (hero.png, footer.png) is left untouched.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
W = 900
H = 304

SANS = "ui-sans-serif,-apple-system,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'SFMono-Regular','Maple Mono NF CN',Menlo,Consolas,monospace"

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "surface": "#161b22",
        "border": "#30363d",
        "text": "#f0f6fc",
        "muted": "#8b949e",
        "subtle": "#6e7681",
        "divider": "#21262d",
        "accent": "#8be4ff",
        "accent_soft": "#ffa6c8",
        "heat": ["#161b22", "#1f3a63", "#2d60a8", "#58a6ff", "#ffd89b"],
        "heat_stroke": "#21262d",
        "lang_colors": {
            "Kotlin": "#a78bfa",
            "TypeScript": "#60a5fa",
            "QML": "#6ee7b7",
            "Shell": "#fbbf24",
            "Python": "#7dd3fc",
            "CSS": "#f472b6",
            "Other": "#64748b",
        },
    },
    "light": {
        "bg": "#ffffff",
        "surface": "#f6f8fa",
        "border": "#d0d7de",
        "text": "#1f2328",
        "muted": "#59636e",
        "subtle": "#818b98",
        "divider": "#e8ecef",
        "accent": "#0969da",
        "accent_soft": "#bf3989",
        "heat": ["#eff2f5", "#c6dcfa", "#7ab3f2", "#2f81f7", "#e07a5f"],
        "heat_stroke": "#e1e6eb",
        "lang_colors": {
            "Kotlin": "#7c3aed",
            "TypeScript": "#2563eb",
            "QML": "#059669",
            "Shell": "#d97706",
            "Python": "#0284c7",
            "CSS": "#db2777",
            "Other": "#64748b",
        },
    },
}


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


def build_stats_svg(stats: dict, mode: str) -> str:
    t = THEMES[mode]
    weeks = stats.get("contrib_weeks", [])[-53:]
    flat = [n for w in weeks for n in w]
    active_days = sum(1 for n in flat if n > 0)
    peak_day = max(flat) if flat else 0

    parts: list[str] = [
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>',
    ]

    # Header row: clean title + 4 inline KPI figures
    parts.append(text(28, 38, "Contribution Activity", 14.5, t["text"], weight=600))
    parts.append(text(28, 56, f'{stats["total_contributions"]} contributions in the last year  ·  {active_days} active days  ·  peak {peak_day}/day', 11.5, t["muted"]))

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

    # Clean GitHub-style contribution grid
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

    # Compact Less -> More legend right-aligned flush under heatmap
    ly = y0 + 7 * step + 10
    grid_right = x0 + grid_w
    parts.append(text(grid_right - 102, ly + 8.5, "Less", 10, t["subtle"], anchor="end", weight=500))
    for i, c in enumerate(t["heat"]):
        stroke = f' stroke="{t["heat_stroke"]}" stroke-width="0.6"' if i == 0 else ""
        parts.append(f'<rect x="{grid_right - 95 + i * 13:.1f}" y="{ly:.1f}" width="10" height="10" rx="2.5" fill="{c}"{stroke}/>')
    parts.append(text(grid_right, ly + 8.5, "More", 10, t["subtle"], anchor="end", weight=500))

    # Divider before language section
    parts.append(f'<line x1="28" y1="220" x2="{W - 28}" y2="220" stroke="{t["divider"]}" stroke-width="1"/>')

    # Language breakdown bar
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

    # Evenly spaced horizontal legend row with generous padding for uppercase names like QML/CSS
    n_langs = max(1, len(langs))
    col_w = bar_w / n_langs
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
    for mode in ("dark", "light"):
        out = ASSETS / f"stats-{mode}.svg"
        out.write_text(build_stats_svg(stats, mode), encoding="utf-8")
    print("Wrote stats-dark.svg and stats-light.svg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
