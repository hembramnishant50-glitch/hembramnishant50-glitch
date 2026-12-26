#!/usr/bin/env python3
"""Generate a smooth, seamless looping Itachi Uchiha animated profile GIF (assets/itachi-pfp.gif).

Renders high-resolution pure-vector SVG frames with rsvg-convert and encodes them via
ffmpeg palettegen/paletteuse for crisp obsidian blacks, glowing blood-moon crimson,
morphing 3-Tomoe -> Mangekyō Sharingan eyes, flapping Uchiha crows, and rising embers.
"""
from __future__ import annotations

import math
import random
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_GIF = ROOT / "assets" / "itachi-pfp.gif"
SIZE = 420
FRAMES = 36
FPS = 15


def ease_in_out(t: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * t)


def akatsuki_cloud(cx: float, cy: float, sc: float = 1.0, opacity: float = 0.9) -> str:
    """Crisp iconic Akatsuki red cloud with white inner trim."""
    d = (
        "M-28,6 C-34,-2 -28,-12 -18,-10 C-15,-22 2,-24 9,-13 "
        "C18,-18 30,-10 28,2 C36,4 35,16 24,16 L-20,16 C-30,16 -33,10 -28,6 Z"
    )
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({sc:.2f})" opacity="{opacity:.2f}">'
        f'<path d="{d}" fill="#d9142f" stroke="#f5ecef" stroke-width="2.0" stroke-linejoin="round"/>'
        f'<path d="M-16,4 C-16,-4 -6,-8 0,-2 C6,-6 16,-2 14,6" fill="none" stroke="#f5ecef" stroke-width="1.3" stroke-linecap="round" opacity="0.88"/>'
        f"</g>"
    )


def sharingan_eye(
    cx: float,
    cy: float,
    r: float,
    angle: float,
    mangekyo_mix: float,
    glow: float,
    clip_id: str,
) -> str:
    """Razor-sharp Sharingan clipped strictly inside the almond eye socket."""
    parts: list[str] = [f'<g clip-path="url(#{clip_id})">']
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.18:.1f}" fill="#ff1a38" opacity="{0.20 * glow:.2f}"/>')
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#irisGrad)" stroke="#120408" stroke-width="{r * 0.14:.2f}"/>')
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.62:.1f}" fill="none" stroke="#24050b" stroke-width="{r * 0.08:.2f}" opacity="{1.0 - mangekyo_mix * 0.65:.2f}"/>')

    parts.append(f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({angle:.1f})">')
    if mangekyo_mix < 0.99:
        op_t = 1.0 - mangekyo_mix
        for i in range(3):
            a = i * 120
            parts.append(
                f'<g transform="rotate({a})" opacity="{op_t:.2f}">'
                f'<circle cx="0" cy="{-r * 0.60:.2f}" r="{r * 0.17:.2f}" fill="#0a0305"/>'
                f'<path d="M{r * 0.08:.2f},{-r * 0.66:.2f} Q{r * 0.24:.2f},{-r * 0.56:.2f} {r * 0.12:.2f},{-r * 0.40:.2f} Q{r * 0.08:.2f},{-r * 0.50:.2f} {-r * 0.02:.2f},{-r * 0.52:.2f} Z" fill="#0a0305"/>'
                f"</g>"
            )
    if mangekyo_mix > 0.01:
        op_m = mangekyo_mix
        parts.append(f'<g opacity="{op_m:.2f}">')
        for i in range(3):
            a = i * 120
            parts.append(
                f'<path d="M0,0 C{r * 0.28:.2f},{-r * 0.20:.2f} {r * 0.42:.2f},{-r * 0.58:.2f} 0,{-r * 0.94:.2f} '
                f'C{-r * 0.10:.2f},{-r * 0.55:.2f} {-r * 0.05:.2f},{-r * 0.28:.2f} 0,0 Z" '
                f'fill="#090305" transform="rotate({a})"/>'
            )
        parts.append(f'<circle cx="0" cy="0" r="{r * 0.34:.2f}" fill="#090305"/>')
        parts.append("</g>")
    parts.append("</g>")

    if mangekyo_mix > 0.3:
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.14:.2f}" fill="#ff2442" opacity="{mangekyo_mix:.2f}"/>')
    else:
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.18:.2f}" fill="#090305"/>')
    parts.append(f'<circle cx="{cx - r * 0.30:.1f}" cy="{cy - r * 0.30:.2f}" r="{r * 0.15:.2f}" fill="#fff0f3" opacity="0.92"/>')
    parts.append("</g>")
    return "".join(parts)


def crow_silhouette(cx: float, cy: float, sc: float, flap_phase: float, tilt: float = 0.0) -> str:
    wing_y = -18 * math.sin(flap_phase)
    wing_tip_y = -26 * math.sin(flap_phase - 0.35)
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({tilt:.1f}) scale({sc:.2f})">'
        f'<path d="M-2,-1 Q-16,{wing_y:.1f} -32,{wing_tip_y:.1f} Q-20,{wing_y * 0.3 + 5:.1f} -6,4 Z" fill="#0d080c"/>'
        f'<path d="M4,-1 Q14,{wing_y * 0.92:.1f} 30,{wing_tip_y * 0.9:.1f} Q18,{wing_y * 0.25 + 6:.1f} 4,5 Z" fill="#070407"/>'
        f'<path d="M-12,1 Q0,-5 12,0 L18,-2 L14,2 Q2,7 -10,5 L-22,9 L-18,3 L-23,1 Z" fill="#060306"/>'
        f'<circle cx="11" cy="-0.2" r="1.2" fill="#ff2a44"/>'
        f"</g>"
    )


def feather(cx: float, cy: float, sc: float, rot: float, color: str = "#11080e", edge: str = "#dc143c") -> str:
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f}) scale({sc:.2f})">'
        f'<path d="M0,-12 C5,-6 4.5,6 0,13 C-4.5,6 -5,-6 0,-12 Z" fill="{color}" stroke="{edge}" stroke-width="0.6" opacity="0.92"/>'
        f'<line x1="0" y1="-11" x2="0" y2="14" stroke="{edge}" stroke-width="0.7" opacity="0.65"/>'
        f"</g>"
    )


def render_frame(idx: int) -> str:
    t = idx / FRAMES
    tau = 2.0 * math.pi * t
    W = H = SIZE

    if t < 0.18:
        ms_mix = 0.0
    elif t < 0.34:
        ms_mix = ease_in_out((t - 0.18) / 0.16)
    elif t < 0.80:
        ms_mix = 1.0
    elif t < 0.96:
        ms_mix = 1.0 - ease_in_out((t - 0.80) / 0.16)
    else:
        ms_mix = 0.0

    eye_angle = 360.0 * t + 360.0 * ease_in_out(t)
    glow = 0.65 + 0.35 * (0.5 + 0.5 * math.sin(tau * 2.0 - math.pi / 2))
    breath_y = 2.0 * math.sin(tau)
    headband_sheen_x = -110 + 240 * t
    hair_sway = 2.6 * math.sin(tau + 0.4)

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<defs>",
        '<linearGradient id="bgSky" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#060408"/>'
        '<stop offset="48%" stop-color="#19070e"/>'
        '<stop offset="82%" stop-color="#3c0b16"/>'
        '<stop offset="100%" stop-color="#120509"/>'
        "</linearGradient>",
        '<radialGradient id="bloodMoon" cx="46%" cy="42%" r="54%">'
        '<stop offset="0%" stop-color="#ff5a6b"/>'
        '<stop offset="55%" stop-color="#dc143c"/>'
        '<stop offset="100%" stop-color="#6b0719"/>'
        "</radialGradient>",
        '<radialGradient id="moonAura" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#ff1f3d" stop-opacity="0.52"/>'
        '<stop offset="55%" stop-color="#a80a22" stop-opacity="0.22"/>'
        '<stop offset="100%" stop-color="#060408" stop-opacity="0"/>'
        "</radialGradient>",
        '<radialGradient id="irisGrad" cx="45%" cy="42%" r="58%">'
        '<stop offset="0%" stop-color="#ff3b52"/>'
        '<stop offset="65%" stop-color="#cc0c29"/>'
        '<stop offset="100%" stop-color="#5c0211"/>'
        "</radialGradient>",
        '<linearGradient id="hairGrad" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#221b26"/>'
        '<stop offset="45%" stop-color="#0d090f"/>'
        '<stop offset="100%" stop-color="#050306"/>'
        "</linearGradient>",
        '<linearGradient id="cloakGrad" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#18121a"/>'
        '<stop offset="100%" stop-color="#080509"/>'
        "</linearGradient>",
        '<linearGradient id="plateGrad" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#585461"/>'
        '<stop offset="45%" stop-color="#b0abbb"/>'
        '<stop offset="70%" stop-color="#6d6878"/>'
        '<stop offset="100%" stop-color="#3f3b47"/>'
        "</linearGradient>",
        '<linearGradient id="glintGrad" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#ffe8ed" stop-opacity="0.72"/>'
        '<stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>'
        "</linearGradient>",
        '<linearGradient id="ringGrad" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#ff2e4c"/>'
        '<stop offset="50%" stop-color="#7a0718"/>'
        '<stop offset="100%" stop-color="#ff5a6b"/>'
        "</linearGradient>",
        '<clipPath id="outerClip"><rect x="0" y="0" width="420" height="420" rx="34"/></clipPath>',
        '<clipPath id="plateClip"><rect x="-56" y="-110" width="112" height="32" rx="6"/></clipPath>',
        '<clipPath id="eyeL"><path d="M-50,-46 Q-31,-54 -12,-43 Q-31,-36 -50,-46 Z"/></clipPath>',
        '<clipPath id="eyeR"><path d="M50,-46 Q31,-54 12,-43 Q31,-36 50,-46 Z"/></clipPath>',
        "</defs>",
        '<g clip-path="url(#outerClip)">',
        f'<rect width="{W}" height="{H}" fill="url(#bgSky)"/>',
        f'<circle cx="210" cy="180" r="{178 + 7 * math.sin(tau):.1f}" fill="url(#moonAura)"/>',
        f'<circle cx="210" cy="180" r="134" fill="url(#bloodMoon)"/>',
        f'<g opacity="0.22" transform="translate({16 * math.sin(tau):.1f},0)">'
        '<path d="M20,204 Q120,186 210,200 Q300,188 400,206 L400,228 Q280,218 190,224 Q110,214 20,226 Z" fill="#18050b"/>'
        "</g>",
        akatsuki_cloud(64 + 5 * math.sin(tau), 68, 0.78, 0.70),
        akatsuki_cloud(356 - 5 * math.sin(tau), 88, 0.66, 0.58),
    ]

    # Distant crow flock
    for offset, base_y, sc, spd, tilt in [
        (0.0, 122, 0.52, 1.0, -8),
        (0.36, 86, 0.40, 1.2, -12),
        (0.68, 162, 0.46, 0.9, -6),
    ]:
        p = (t + offset) % 1.0
        cx = -50 + p * (W + 100)
        cy = base_y + 16 * math.sin(p * math.pi * 2.0)
        svg.append(crow_silhouette(cx, cy, sc, tau * 3.0 * spd + offset * 6.0, tilt))

    # --- ITACHI UCHIHA PORTRAIT ---
    px, py = 210, 260 + breath_y
    svg.append(f'<g transform="translate({px:.1f},{py:.1f})">')

    # Back flowing hair
    svg.append(
        '<path d="M-92,-56 C-110,-142 -66,-194 0,-194 C66,-194 110,-142 92,-56 '
        'C100,-2 92,42 78,68 L-78,68 C-92,42 -100,-2 -92,-56 Z" fill="url(#hairGrad)"/>'
    )

    # Akatsuki high-collar cloak
    svg.append(
        '<path d="M-192,168 C-174,80 -124,36 -72,26 L72,26 C124,36 174,80 192,168 Z" fill="url(#cloakGrad)"/>'
        '<path d="M-192,168 C-174,80 -124,36 -72,26" fill="none" stroke="#ff2644" stroke-width="2.6" opacity="0.54"/>'
        '<path d="M192,168 C174,80 124,36 72,26" fill="none" stroke="#ff2644" stroke-width="2.6" opacity="0.54"/>'
        '<path d="M-90,-4 L-70,82 L0,104 L70,82 L90,-4 L62,14 L0,32 L-62,14 Z" fill="#100b12" stroke="#2d1d28" stroke-width="2"/>'
        '<path d="M-74,4 L-60,74 L0,94 L60,74 L74,4 L52,20 L0,36 L-52,20 Z" fill="#ad0f29"/>'
        '<path d="M-52,20 L0,36 L52,20 L46,74 L0,88 L-46,74 Z" fill="#130b12"/>'
        + akatsuki_cloud(-104, 124, 0.90, 0.94)
    )

    # Neck & iconic necklace ring
    svg.append(
        '<path d="M-27,-8 L27,-8 L29,44 Q0,58 -29,44 Z" fill="#edd1c4"/>'
        '<path d="M-27,-8 L27,-8 L27,16 Q0,30 -27,16 Z" fill="#c9a093" opacity="0.72"/>'
        '<path d="M-23,38 Q0,48 23,38" fill="none" stroke="#261a24" stroke-width="2.2"/>'
        '<circle cx="0" cy="45" r="4.5" fill="none" stroke="#bfb8c7" stroke-width="1.8"/>'
    )

    # Sharp Uchiha face oval
    svg.append(
        '<path d="M-62,-74 C-62,-22 -36,12 0,20 C36,12 62,-22 62,-74 C62,-120 34,-142 0,-142 C-34,-142 -62,-120 -62,-74 Z" fill="#f3d8cd"/>'
        '<path d="M-62,-82 Q0,-64 62,-82 L62,-68 Q0,-52 -62,-68 Z" fill="#3a1b24" opacity="0.24"/>'
    )

    # Iconic Itachi tear-trough lines + calm stoic expression
    svg.append(
        '<path d="M-21,-38 Q-25,-22 -35,-8" fill="none" stroke="#664348" stroke-width="2.2" stroke-linecap="round" opacity="0.84"/>'
        '<path d="M21,-38 Q25,-22 35,-8" fill="none" stroke="#664348" stroke-width="2.2" stroke-linecap="round" opacity="0.84"/>'
        '<path d="M-1,-32 L1,-14 L-3,-11" fill="none" stroke="#b58379" stroke-width="1.5" stroke-linecap="round" opacity="0.72"/>'
        '<path d="M-11,1 Q0,2 11,0" fill="none" stroke="#6b3e42" stroke-width="2.0" stroke-linecap="round"/>'
        '<path d="M-49,-60 Q-30,-63 -11,-54" fill="none" stroke="#11090d" stroke-width="3.0" stroke-linecap="round"/>'
        '<path d="M11,-54 Q30,-63 49,-60" fill="none" stroke="#11090d" stroke-width="3.0" stroke-linecap="round"/>'
    )

    # Almond eyes + clipped piercing Sharingan
    svg.append(
        '<path d="M-50,-46 Q-31,-54 -12,-43 Q-31,-36 -50,-46 Z" fill="#f7eff2"/>'
        '<path d="M50,-46 Q31,-54 12,-43 Q31,-36 50,-46 Z" fill="#f7eff2"/>'
        + sharingan_eye(-31, -45, 9.2, eye_angle, ms_mix, glow, "eyeL")
        + sharingan_eye(31, -45, 9.2, -eye_angle, ms_mix, glow, "eyeR")
        + '<path d="M-52,-46 Q-31,-56 -10,-43" fill="none" stroke="#0c0508" stroke-width="3.8" stroke-linecap="round"/>'
        + '<path d="M52,-46 Q31,-56 10,-43" fill="none" stroke="#0c0508" stroke-width="3.8" stroke-linecap="round"/>'
        + '<path d="M-44,-40 Q-31,-35 -17,-40" fill="none" stroke="#29121a" stroke-width="1.3" opacity="0.65"/>'
        + '<path d="M44,-40 Q31,-35 17,-40" fill="none" stroke="#29121a" stroke-width="1.3" opacity="0.65"/>'
    )

    # Slashed rogue-nin Konoha headband (100% clear emblem + sheen sweep!)
    svg.append(
        '<path d="M-74,-108 Q0,-90 74,-108 L70,-76 Q0,-60 -70,-76 Z" fill="#181520" stroke="#08050a" stroke-width="2"/>'
        '<rect x="-56" y="-110" width="112" height="32" rx="6" fill="url(#plateGrad)" stroke="#2b2633" stroke-width="1.8"/>'
        '<circle cx="-48" cy="-102" r="2.2" fill="#2c2735"/>'
        '<circle cx="48" cy="-102" r="2.2" fill="#2c2735"/>'
        '<circle cx="-48" cy="-86" r="2.2" fill="#2c2735"/>'
        '<circle cx="48" cy="-86" r="2.2" fill="#2c2735"/>'
        '<path d="M0,-85 C-10,-85 -14,-95 -6,-102 C2,-108 14,-100 10,-90 C7,-84 -2,-83 -4,-90 C-5,-94 0,-96 2,-93" fill="none" stroke="#18141e" stroke-width="2.4" stroke-linecap="round"/>'
        '<path d="M-12,-89 L-20,-84 L-11,-96" fill="none" stroke="#18141e" stroke-width="2.2" stroke-linejoin="round"/>'
        '<line x1="-42" y1="-97" x2="42" y2="-91" stroke="#0d060a" stroke-width="3.6" stroke-linecap="round"/>'
        '<line x1="-42" y1="-96" x2="42" y2="-90" stroke="#dc143c" stroke-width="0.9" stroke-linecap="round" opacity="0.72"/>'
        f'<g clip-path="url(#plateClip)">'
        f'<rect x="{headband_sheen_x:.1f}" y="-114" width="38" height="44" fill="url(#glintGrad)" transform="skewX(-20)"/>'
        f"</g>"
    )

    # Sleek Uchiha hair crown & swaying side locks (frames face cleanly, doesn't cover emblem!)
    svg.append(
        '<path d="M-86,-94 C-92,-162 -46,-196 0,-196 C46,-196 92,-162 86,-94 '
        'Q58,-112 24,-108 Q0,-105 -24,-108 Q-58,-112 -86,-94 Z" fill="url(#hairGrad)"/>'
        '<path d="M-86,-96 L-76,-116 L-58,-108 L-68,-92 Z" fill="#0d080f"/>'
        '<path d="M86,-96 L76,-116 L58,-108 L68,-92 Z" fill="#0d080f"/>'
        '<path d="M-66,-156 Q0,-196 66,-156" fill="none" stroke="#ff2e4c" stroke-width="2.2" opacity="0.52"/>'
        '<path d="M-38,-164 Q-8,-174 26,-164" fill="none" stroke="#6c5978" stroke-width="2.8" stroke-linecap="round" opacity="0.42"/>'
        f'<path d="M-66,-92 C-76,-42 -66,18 -56,{68 + hair_sway:.1f} C-50,24 -52,-28 -48,-80 Z" fill="#0b060d"/>'
        f'<path d="M66,-92 C76,-42 66,18 56,{68 - hair_sway:.1f} C50,24 52,-28 48,-80 Z" fill="#0b060d"/>'
        f'<path d="M-66,-86 C-74,-38 -64,16 -55,{62 + hair_sway:.1f}" fill="none" stroke="#dc143c" stroke-width="1.3" opacity="0.52"/>'
        f'<path d="M66,-86 C74,-38 64,16 55,{62 - hair_sway:.1f}" fill="none" stroke="#dc143c" stroke-width="1.3" opacity="0.52"/>'
    )

    svg.append("</g>")

    # Foreground swooping crows
    for offset, base_y, sc, spd, tilt in [
        (0.18, 330, 0.88, 1.0, -14),
        (0.72, 238, 0.64, 1.0, -9),
    ]:
        p = (t + offset) % 1.0
        cx = W + 70 - p * (W + 140)
        cy = base_y - 42 * math.sin(p * math.pi)
        svg.append(crow_silhouette(cx, cy, sc, tau * 3.0 * spd + offset * 5.0, tilt))

    rng = random.Random(42)
    for i in range(8):
        fx0 = rng.uniform(18, W - 18)
        fy0 = rng.uniform(0, H)
        p = (t + i / 8.0) % 1.0
        fy = (fy0 + p * (H + 40)) % (H + 40) - 20
        fx = fx0 + 20 * math.sin(tau + i * 1.4)
        rot = 180 * math.sin(tau + i) + i * 35
        sc = rng.uniform(0.55, 1.0)
        edge = "#ff2a44" if i % 2 == 0 else "#dc143c"
        svg.append(feather(fx, fy, sc, rot, "#0e060b", edge))

    # Rising crimson Amaterasu embers
    for i in range(12):
        ex0 = rng.uniform(22, W - 22)
        p = (t + i / 12.0) % 1.0
        ey = H + 10 - p * 185
        ex = ex0 + 11 * math.sin(tau * 2.0 + i)
        op = math.sin(p * math.pi) * 0.95
        r = rng.uniform(1.6, 3.0)
        col = "#ff3b52" if i % 3 else "#ff8e6b"
        svg.append(
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{r * 2.2:.1f}" fill="#dc143c" opacity="{op * 0.32:.2f}"/>'
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{r:.1f}" fill="{col}" opacity="{op:.2f}"/>'
        )

    # Bottom-right kanji stamp: 鼬 (Itachi)
    svg.append(
        '<text x="392" y="394" text-anchor="end" font-family="\'Noto Sans CJK JP\', sans-serif" '
        'font-size="34" font-weight="900" fill="#ff2644" opacity="0.80">鼬</text>'
    )

    # Outer glowing crimson border
    svg.append(
        f'<rect x="3" y="3" width="{W - 6}" height="{H - 6}" rx="31" fill="none" stroke="url(#ringGrad)" stroke-width="5"/>'
        f'<rect x="9" y="9" width="{W - 18}" height="{H - 18}" rx="25" fill="none" stroke="#ff5a6b" stroke-opacity="0.28" stroke-width="1.2"/>'
        "</g></svg>"
    )
    return "\n".join(svg)


def main() -> int:
    if not shutil.which("rsvg-convert") or not shutil.which("ffmpeg"):
        raise RuntimeError("Both rsvg-convert and ffmpeg are required to build assets/itachi-pfp.gif")

    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="itachi_pfp_") as tmp:
        tdir = Path(tmp)
        for i in range(FRAMES):
            svg_file = tdir / f"f_{i:03d}.svg"
            png_file = tdir / f"f_{i:03d}.png"
            svg_file.write_text(render_frame(i), encoding="utf-8")
            subprocess.run(
                ["rsvg-convert", "-w", str(SIZE), "-h", str(SIZE), str(svg_file), "-o", str(png_file)],
                check=True,
            )

        palette = tdir / "palette.png"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-framerate", str(FPS),
                "-i", str(tdir / "f_%03d.png"),
                "-vf", "palettegen=max_colors=128:stats_mode=diff",
                str(palette),
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-framerate", str(FPS),
                "-i", str(tdir / "f_%03d.png"),
                "-i", str(palette),
                "-lavfi", "paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
                "-loop", "0",
                str(OUT_GIF),
            ],
            check=True,
        )

    size_kb = OUT_GIF.stat().st_size / 1024
    print(f"Generated {OUT_GIF.relative_to(ROOT)} ({size_kb:.1f} KB, {FRAMES} frames @ {FPS}fps, {SIZE}x{SIZE})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
