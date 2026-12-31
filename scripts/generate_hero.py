"""Generates the animated contribution-square hero and divider SVGs (dark + light)."""
import random
from pathlib import Path
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

PITCH = 8
CELL = 6
W, H = 900, 320
OX, OY = 40, 50
AVATAR_CELLS = 28
COARSE = 4
NAME_X = OX + AVATAR_CELLS * PITCH + 5 * PITCH
NAME_ROW0 = 3

THEMES = {
    "dark": dict(dim="#161b22", l1="#0e4429", l2="#006d32", l3="#26a641", l4="#39d353",
                 flash="#aff5b4", txt="#c9d1d9", sub="#8b949e"),
    "light": dict(dim="#ebedf0", l1="#9be9a8", l2="#40c463", l3="#30a14e", l4="#216e39",
                  flash="#0e4429", txt="#24292f", sub="#57606a"),
}

GLYPHS = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
}
CIRCUMFLEX = ["00100", "01010"]
ACCENTED = {"Ê": "E"}


def css(t):
    return f"""
:root{{--dim:{t['dim']};--l1:{t['l1']};--l2:{t['l2']};--l3:{t['l3']};--l4:{t['l4']};--flash:{t['flash']}}}
.l1{{fill:var(--l1)}}.l2{{fill:var(--l2)}}.l3{{fill:var(--l3)}}.l4{{fill:var(--l4)}}
.n{{animation:lit .9s ease-out backwards}}
.t{{animation:lit .9s ease-out backwards,tw 4s ease-in-out infinite}}
.f{{opacity:1;transform-box:fill-box;transform-origin:center;animation:pop .5s ease-out backwards}}
.b{{opacity:0;animation:coarse 2.6s ease-in-out both}}
.a{{opacity:0;animation:amb 7s ease-in-out infinite}}
.w{{fill:var(--dim);animation:wave 4.5s ease-in-out infinite}}
.sub{{font-family:'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace;opacity:0;animation:fade 1s ease-out 3.4s forwards}}
@keyframes lit{{0%{{fill:var(--dim)}}45%{{fill:var(--flash)}}}}
@keyframes tw{{0%,100%{{opacity:1}}50%{{opacity:.55}}}}
@keyframes pop{{0%{{opacity:0;transform:scale(.2)}}100%{{opacity:1;transform:scale(1)}}}}
@keyframes coarse{{0%{{opacity:0}}18%{{opacity:1}}65%{{opacity:1}}100%{{opacity:0}}}}
@keyframes amb{{0%,100%{{opacity:0}}50%{{opacity:.9}}}}
@keyframes fade{{to{{opacity:1}}}}
@keyframes wave{{0%,60%,100%{{fill:var(--dim)}}15%{{fill:var(--l4)}}30%{{fill:var(--l2)}}45%{{fill:var(--l1)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.sub{{opacity:1}}.b{{opacity:0}}}}
"""


def rect(x, y, cls, delay=None, fill=None):
    style = f' style="animation-delay:{delay}"' if delay else ""
    fill_attr = f' fill="{fill}"' if fill else ""
    return f'<rect class="{cls}" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="1.5"{fill_attr}{style}/>'


def fade_mask(width, height):
    return (
        '<linearGradient id="g" x1="0" x2="1" y1="0" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="fade"><rect width="{width}" height="{height}" fill="url(#g)"/></mask>'
    )


def bg_pattern(y_off):
    return (
        f'<pattern id="grid" x="0" y="{y_off}" width="{PITCH}" height="{PITCH}" patternUnits="userSpaceOnUse">'
        f'<rect width="{CELL}" height="{CELL}" rx="1.5" fill="var(--dim)"/></pattern>'
    )


def text_cells(text, x0, row0, rng, base_delay):
    out, col = [], 0
    for ch in text:
        if ch == " ":
            col += 3
            continue
        base = ACCENTED.get(ch, ch)
        rows = GLYPHS[base]
        for r, line in enumerate(rows):
            for c, bit in enumerate(line):
                if bit == "1":
                    out.append(cell_for(x0 + (col + c) * PITCH, (row0 + r) * PITCH + OY, col + c, rng, base_delay))
        if ch in ACCENTED:
            for r, line in enumerate(CIRCUMFLEX):
                for c, bit in enumerate(line):
                    if bit == "1":
                        out.append(cell_for(x0 + (col + c) * PITCH, (row0 - 2 + r) * PITCH + OY, col + c, rng, base_delay))
        col += 6
    return out


def cell_for(x, y, col, rng, base_delay):
    level = rng.choices(["l2", "l3", "l4"], weights=[15, 35, 50])[0]
    delay = base_delay + col * 0.045 + rng.random() * 0.12
    if rng.random() < 0.12:
        return rect(x, y, f"{level} t", f"{delay:.2f}s,{4 + rng.random() * 4:.2f}s")
    return rect(x, y, f"{level} n", f"{delay:.2f}s")


def avatar_cells(rng):
    img = Image.open(ASSETS / "avatar.png").convert("RGB")
    img = ImageEnhance.Contrast(img).enhance(1.12)
    fine = img.resize((AVATAR_CELLS, AVATAR_CELLS), Image.BOX)
    blocks = AVATAR_CELLS // COARSE
    coarse = img.resize((blocks, blocks), Image.BOX)
    out = []
    for by in range(blocks):
        for bx in range(blocks):
            r, g, b = coarse.getpixel((bx, by))
            x, y = OX + bx * COARSE * PITCH, OY + by * COARSE * PITCH
            size = COARSE * PITCH - (PITCH - CELL)
            delay = f"{0.1 + (bx + by) * 0.05 + rng.random() * 0.15:.2f}s"
            out.append(
                f'<rect class="b" x="{x}" y="{y}" width="{size}" height="{size}" rx="3" '
                f'fill="#{r:02x}{g:02x}{b:02x}" style="animation-delay:{delay}"/>'
            )
    for cy in range(AVATAR_CELLS):
        for cx in range(AVATAR_CELLS):
            r, g, b = fine.getpixel((cx, cy))
            delay = f"{1.3 + cy * 0.035 + rng.random() * 0.5:.2f}s"
            out.append(rect(OX + cx * PITCH, OY + cy * PITCH, "f", delay, f"#{r:02x}{g:02x}{b:02x}"))
    return out


def ambient_cells(rng, count=80):
    avatar_box = (OX - PITCH, OY - PITCH, OX + AVATAR_CELLS * PITCH + PITCH, OY + AVATAR_CELLS * PITCH + PITCH)
    text_box = (NAME_X - PITCH, 66, NAME_X + 62 * PITCH + PITCH, 300)
    out, used = [], set()
    while len(out) < count:
        x, y = rng.randrange(1, W // PITCH - 1) * PITCH, OY + rng.randrange(-5, 33) * PITCH
        if not (2 <= y <= H - PITCH) or (x, y) in used:
            continue
        inside = lambda b: b[0] <= x < b[2] and b[1] <= y < b[3]
        if inside(avatar_box) or inside(text_box):
            continue
        used.add((x, y))
        level = rng.choice(["l1", "l2", "l2", "l3"])
        out.append(rect(x, y, f"{level} a", f"{3 + rng.random() * 8:.2f}s"))
    return out


def hero(theme):
    t = THEMES[theme]
    rng = random.Random(7)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        'aria-label="Lucas Damas Corrêa — Fullstack Developer">',
        f"<style>{css(t)}</style>",
        f"<defs>{bg_pattern(OY % PITCH)}{fade_mask(W, H)}</defs>",
        f'<rect width="{W}" height="{H}" fill="url(#grid)" mask="url(#fade)"/>',
    ]
    parts += ambient_cells(rng)
    parts += avatar_cells(rng)
    parts += text_cells("LUCAS DAMAS", NAME_X, NAME_ROW0, rng, 0.9)
    parts += text_cells("CORRÊA", NAME_X, NAME_ROW0 + 10, rng, 1.5)
    sub_x = NAME_X
    parts.append(
        f'<text class="sub" x="{sub_x}" y="244" font-size="15" fill="{t["txt"]}">'
        "Fullstack Developer @ CI&amp;T  ·  Founder @ Whodo</text>"
    )
    parts.append(
        f'<text class="sub" x="{sub_x}" y="268" font-size="13" fill="{t["sub"]}">'
        ".NET · Angular · Go · Node.js · React</text>"
    )
    lx = W - 40 - 5 * PITCH - 90
    parts.append(f'<text class="sub" x="{lx}" y="306" font-size="11" fill="{t["sub"]}">Menos</text>')
    for i, lvl in enumerate(["dim", "l1", "l2", "l3", "l4"]):
        parts.append(
            f'<rect class="sub" x="{lx + 40 + i * PITCH}" y="297" width="{CELL}" height="{CELL}" rx="1.5" fill="var(--{lvl})"/>'
        )
    parts.append(f'<text class="sub" x="{lx + 40 + 5 * PITCH + 4}" y="306" font-size="11" fill="{t["sub"]}">Mais</text>')
    parts.append("</svg>")
    return "".join(parts)


def divider(theme):
    t = THEMES[theme]
    dw, dh = 900, 24
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{dw}" height="{dh}" viewBox="0 0 {dw} {dh}">',
        f"<style>{css(t)}</style>",
        f"<defs>{fade_mask(dw, dh)}</defs>",
        '<g mask="url(#fade)">',
    ]
    for row in range(3):
        for col in range(dw // PITCH):
            delay = f"{col * 0.06 + row * 0.18:.2f}s"
            parts.append(rect(col * PITCH + 1, row * PITCH, "w", delay))
    parts += ["</g>", "</svg>"]
    return "".join(parts)


if __name__ == "__main__":
    for theme in THEMES:
        (ASSETS / f"hero-{theme}.svg").write_text(hero(theme), encoding="utf-8")
        (ASSETS / f"divider-{theme}.svg").write_text(divider(theme), encoding="utf-8")
        print("wrote", theme)
