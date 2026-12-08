"""The board: teacher-core's lines, with a picture in a strip under them.

Our own simple drawings in Emkay's colours – symbols and buildings, never a
person, a prophet or a holy figure, and no photos:

* the symbols: star of David, cross, crescent and star, Om, the dharma wheel
  and the humanists' happy human (a plain figure with raised arms)
* the buildings: synagogue, church, mosque, mandir, Buddhist temple – and an
  empty dashed outline where a worldview has no holy building
* the choices as tiles side by side, each with its symbol – the answer lit
  up once it has been said
* "in common or different?": two circles that overlap, the overlap lit up
  for "in common", the two outer parts for "different"
* the year: twelve months side by side with each festival's symbol in its
  month, and the celebrations with no fixed date under them

Every religion and worldview is drawn the same way: the same size, the same
white line on the same tile. A small line at the bottom says that the texts
are not reviewed yet.

The board knows no language: ``label(id)`` gives the words for a tile.
"""
import math
from html import escape

from ovos_teacher_core import board as core

WIDTH, HEIGHT, STRIP = 960, 600, 200
BG, CARD, LINE = core.BACKGROUND, core.CARD, core.LINE
WHITE, DIM, ACCENT, AMBER = core.TEXT, core.DIM, core.ACCENT, core.AMBER
FONT = 'font-family="DejaVu Sans, Arial, sans-serif"'
#: the same white line for every symbol and building
INK = 'fill="none" stroke="#ffffff" stroke-linecap="round" stroke-linejoin="round"'


def _text(x, y, s, size=22, c=DIM, bold=True, font=FONT):
    weight = ' font-weight="bold"' if bold else ""
    return (f'<text x="{x:.0f}" y="{y:.0f}" {font} font-size="{size}"{weight} fill="{c}" '
            f'text-anchor="middle">{escape(str(s))}</text>')


# ---- symbols: all drawn in a box of the same size, centred on (cx, cy) ----------

def symbol(name: str, cx: float, cy: float, r: float = 40, width: float = None) -> str:
    w = width or max(3, r * 0.14)
    ink = f'{INK} stroke-width="{w:.1f}"'
    if name == "cross":
        return (f'<path d="M{cx} {cy - r} V{cy + r} M{cx - r * 0.62} {cy - r * 0.38} H{cx + r * 0.62}" '
                f'{INK} stroke-width="{w * 1.6:.1f}"/>')
    if name == "star_of_david":
        up = " ".join(f"{cx + r * math.sin(math.radians(a)):.1f},{cy - r * math.cos(math.radians(a)):.1f}"
                      for a in (0, 120, 240))
        down = " ".join(f"{cx + r * math.sin(math.radians(a)):.1f},{cy - r * math.cos(math.radians(a)):.1f}"
                        for a in (60, 180, 300))
        return f'<polygon points="{up}" {ink}/><polygon points="{down}" {ink}/>'
    if name == "crescent_star":
        # a crescent: a white disc with a tile-coloured disc over it, and a small star
        star = " ".join(
            f"{cx + r * 0.45 + (r * 0.26 if i % 2 == 0 else r * 0.11) * math.sin(math.radians(i * 36)):.1f},"
            f"{cy - (r * 0.26 if i % 2 == 0 else r * 0.11) * math.cos(math.radians(i * 36)):.1f}"
            for i in range(10))
        return (f'<circle cx="{cx - r * 0.18:.1f}" cy="{cy}" r="{r * 0.82:.1f}" fill="#ffffff"/>'
                f'<circle cx="{cx + r * 0.08:.1f}" cy="{cy}" r="{r * 0.68:.1f}" fill="{CARD}"/>'
                f'<polygon points="{star}" fill="#ffffff"/>')
    if name == "om":
        # ॐ drawn as lines – not as a letter, which many devices have no font for
        def pt(x, y):
            return f"{cx + x * r:.1f} {cy + y * r:.1f}"
        return (f'<path d="M{pt(-0.62, -0.5)} C{pt(-0.4, -0.85)} {pt(0.2, -0.75)} {pt(0.02, -0.28)} '
                f'M{pt(-0.3, -0.26)} C{pt(0.35, -0.3)} {pt(0.4, 0.6)} {pt(-0.15, 0.62)} '
                f'C{pt(-0.42, 0.62)} {pt(-0.6, 0.48)} {pt(-0.66, 0.3)} '
                f'M{pt(0.22, 0.0)} C{pt(0.45, -0.3)} {pt(0.85, -0.2)} {pt(0.8, 0.2)} '
                f'C{pt(0.76, 0.5)} {pt(0.5, 0.62)} {pt(0.62, 0.9)} '
                f'M{pt(0.2, -0.78)} Q{pt(0.47, -0.55)} {pt(0.74, -0.78)}" {ink}/>'
                f'<circle cx="{cx + 0.47 * r:.1f}" cy="{cy - 0.98 * r:.1f}" r="{w * 0.85:.1f}" fill="#ffffff"/>')
    if name == "dharma_wheel":
        spokes = "".join(f'M{cx} {cy} L{cx + r * 0.8 * math.sin(math.radians(a)):.1f} '
                         f'{cy - r * 0.8 * math.cos(math.radians(a)):.1f} ' for a in range(0, 360, 45))
        knobs = "".join(f'<circle cx="{cx + r * 0.98 * math.sin(math.radians(a)):.1f}" '
                        f'cy="{cy - r * 0.98 * math.cos(math.radians(a)):.1f}" r="{w * 0.8:.1f}" fill="#ffffff"/>'
                        for a in range(0, 360, 45))
        return (f'<circle cx="{cx}" cy="{cy}" r="{r * 0.8:.1f}" {ink}/><path d="{spokes}" {ink}/>'
                f'<circle cx="{cx}" cy="{cy}" r="{r * 0.18:.1f}" fill="#ffffff"/>{knobs}')
    if name == "happy_human":
        # a plain figure with its arms raised – our own simple drawing
        return (f'<circle cx="{cx}" cy="{cy - r * 0.55:.1f}" r="{r * 0.2:.1f}" fill="#ffffff"/>'
                f'<path d="M{cx} {cy + r} C{cx} {cy + r * 0.2} {cx} {cy - r * 0.1} {cx - r * 0.75:.1f} {cy - r * 0.8:.1f} '
                f'M{cx} {cy + r * 0.1:.1f} C{cx + r * 0.3:.1f} {cy - r * 0.1:.1f} {cx + r * 0.6:.1f} {cy - r * 0.4:.1f} '
                f'{cx + r * 0.75:.1f} {cy - r * 0.8:.1f}" {ink}/>')
    return ""


# ---- buildings: the same size, standing on the same line ------------------------

def building(name, cx: float, base: float, h: float = 120) -> str:
    """A building ``h`` high standing on ``base``; None: an empty dashed outline."""
    w = h * 0.9
    ink = f'{INK} stroke-width="5"'
    x0, x1, top = cx - w / 2, cx + w / 2, base - h
    if name == "church":
        return (f'<path d="M{x0} {base} V{base - h * 0.45} L{cx - w * 0.15} {base - h * 0.62} '
                f'L{cx + w * 0.2} {base - h * 0.45} H{x1} V{base} Z" {ink}/>'
                f'<path d="M{cx - w * 0.3} {base} V{base - h * 0.55} M{cx - w * 0.3} {base - h * 0.55} '
                f'L{cx - w * 0.3} {top + h * 0.18} M{cx - w * 0.3} {top} V{top + h * 0.16} '
                f'M{cx - w * 0.36} {top + h * 0.06} H{cx - w * 0.24}" {ink}/>'
                f'<path d="M{cx + w * 0.22} {base} V{base - h * 0.22} Q{cx + w * 0.3} {base - h * 0.3} '
                f'{cx + w * 0.38} {base - h * 0.22} V{base}" {ink}/>')
    if name == "synagogue":
        return (f'<path d="M{x0} {base} V{base - h * 0.62} Q{cx} {top + h * 0.05} {x1} {base - h * 0.62} V{base} Z" {ink}/>'
                f'<path d="M{cx - w * 0.1} {base} V{base - h * 0.22} Q{cx} {base - h * 0.32} {cx + w * 0.1} '
                f'{base - h * 0.22} V{base}" {ink}/>'
                + symbol("star_of_david", cx, base - h * 0.5, h * 0.12, width=3))
    if name == "mosque":
        xl, xr, yb = cx - w * 0.36, cx + w * 0.12, base - h * 0.36
        xm = (xl + xr) / 2
        return (f'<path d="M{x0 + w * 0.02} {base} V{yb} H{cx + w * 0.22} V{base}" {ink}/>'
                f'<path d="M{xl} {yb} C{xl} {yb - h * 0.3} {xm - w * 0.06} {yb - h * 0.34} {xm} {yb - h * 0.46} '
                f'C{xm + w * 0.06} {yb - h * 0.34} {xr} {yb - h * 0.3} {xr} {yb} M{xm} {yb - h * 0.46} '
                f'V{yb - h * 0.56}" {ink}/>'
                f'<path d="M{cx - w * 0.2} {base} V{base - h * 0.16} Q{cx - w * 0.12} {base - h * 0.26} '
                f'{cx - w * 0.04} {base - h * 0.16} V{base}" {ink}/>'
                f'<path d="M{x1 - w * 0.16} {base} V{top + h * 0.24} M{x1 - w * 0.04} {base} V{top + h * 0.24} '
                f'M{x1 - w * 0.2} {top + h * 0.3} H{x1} M{x1 - w * 0.16} {top + h * 0.24} L{x1 - w * 0.1} {top} '
                f'L{x1 - w * 0.04} {top + h * 0.24}" {ink}/>')
    if name == "mandir":
        return (f'<path d="M{x0 + w * 0.05} {base} V{base - h * 0.3} H{x1 - w * 0.05} V{base}" {ink}/>'
                f'<path d="M{cx - w * 0.3} {base - h * 0.3} Q{cx - w * 0.3} {top + h * 0.3} {cx} {top + h * 0.1} '
                f'Q{cx + w * 0.3} {top + h * 0.3} {cx + w * 0.3} {base - h * 0.3}" {ink}/>'
                f'<path d="M{cx - w * 0.22} {base - h * 0.5} H{cx + w * 0.22} M{cx - w * 0.14} {base - h * 0.68} '
                f'H{cx + w * 0.14} M{cx} {top + h * 0.1} V{top} L{cx + w * 0.14} {top + h * 0.05} L{cx} {top + h * 0.1}" {ink}/>'
                f'<path d="M{cx - w * 0.1} {base} V{base - h * 0.16} H{cx + w * 0.1} V{base}" {ink}/>')
    if name == "vihara":
        return (f'<path d="M{x0 + w * 0.1} {base} H{x1 - w * 0.1} M{x0 + w * 0.15} {base} V{base - h * 0.12} '
                f'H{x1 - w * 0.15} V{base}" {ink}/>'
                f'<path d="M{cx - w * 0.3} {base - h * 0.12} Q{cx - w * 0.3} {base - h * 0.55} {cx} {base - h * 0.55} '
                f'Q{cx + w * 0.3} {base - h * 0.55} {cx + w * 0.3} {base - h * 0.12}" {ink}/>'
                f'<path d="M{cx - w * 0.08} {base - h * 0.55} V{base - h * 0.64} H{cx + w * 0.08} V{base - h * 0.55} '
                f'M{cx} {base - h * 0.64} V{top} M{cx - w * 0.06} {base - h * 0.74} H{cx + w * 0.06} '
                f'M{cx - w * 0.045} {base - h * 0.84} H{cx + w * 0.045}" {ink}/>')
    # no holy building
    return (f'<path d="M{x0 + w * 0.1} {base} V{base - h * 0.55} L{cx} {top + h * 0.1} L{x1 - w * 0.1} '
            f'{base - h * 0.55} V{base} Z" fill="none" stroke="{DIM}" stroke-width="4" '
            f'stroke-dasharray="12 10" stroke-linejoin="round"/>')


# ---- the strip -----------------------------------------------------------------

def _revealed(b: dict) -> bool:
    """Has the working begun? Then the answer may be lit up."""
    step = b.get("step")
    return step is not None and step >= 0 and not b.get("solving")


def _tiles(ids, x0, x1, y, label, lit=None, symbols=None, h=STRIP - 30):
    """Tiles side by side, the same size: a symbol (if given) and the name."""
    out, gap = [], 16
    w = (x1 - x0 - gap * (len(ids) - 1)) / max(len(ids), 1)
    for i, rid in enumerate(ids):
        x = x0 + i * (w + gap)
        on = rid == lit
        out.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{h}" rx="22" fill="{CARD}" '
                   f'stroke="{ACCENT if on else LINE}" stroke-width="{5 if on else 3}"/>')
        if symbols:
            out.append(symbol(symbols[i], x + w / 2, y + h * 0.4, h * 0.24))
            out.append(_text(x + w / 2, y + h - 16, label(rid), 22, ACCENT if on else DIM))
        else:
            out.append(_text(x + w / 2, y + h / 2 + 10, label(rid), 30, ACCENT if on else WHITE))
    return "".join(out)


def picture(b: dict, label, symbol_of) -> str:
    """The strip for the problem's drawing, or "" when it has none."""
    d = b.get("drawing") or {}
    scene = d.get("scene")
    y = HEIGHT - STRIP + 4
    lit = d.get("answer") if _revealed(b) else None
    if scene == "choose":
        return _tiles(d["tiles"], 40, WIDTH - 40, y, label, lit, [symbol_of(t) for t in d["tiles"]])
    if scene == "names":
        return _tiles(d["tiles"], 40, WIDTH - 40, y, label, lit)
    if scene in ("symbol", "building"):
        big = (f'<rect x="40" y="{y}" width="200" height="{STRIP - 30}" rx="22" fill="{CARD}" '
               f'stroke="{LINE}" stroke-width="3"/>')
        if scene == "symbol":
            big += symbol(d["symbol"], 140, y + (STRIP - 30) / 2, 56)
        else:
            big += building(d.get("building"), 140, y + STRIP - 48, 128)
        return big + _tiles(d["tiles"], 260, WIDTH - 40, y, label, lit)
    if scene == "venn":
        cy, r, cx = y + (STRIP - 30) / 2, 82, WIDTH / 2
        a, b2 = d["a"], d["b"]
        answer = d.get("answer") if _revealed(b) else None
        both = ACCENT if answer == "common" else LINE
        each = ACCENT if answer == "different" else LINE
        out = [f'<circle cx="{cx - 60}" cy="{cy}" r="{r}" fill="{CARD}" stroke="{each}" stroke-width="5"/>',
               f'<circle cx="{cx + 60}" cy="{cy}" r="{r}" fill="{CARD}" fill-opacity="0.6" stroke="{each}" stroke-width="5"/>']
        if answer == "common":
            # the overlap lit up
            out.append(f'<clipPath id="lens"><circle cx="{cx - 60}" cy="{cy}" r="{r}"/></clipPath>'
                       f'<circle cx="{cx + 60}" cy="{cy}" r="{r}" fill="{ACCENT}" fill-opacity="0.35" '
                       f'stroke="{both}" stroke-width="5" clip-path="url(#lens)"/>')
        out.append(symbol(symbol_of(a), cx - 100, cy, 30))
        out.append(symbol(symbol_of(b2), cx + 100, cy, 30))
        out.append(_text(cx - 260, cy + 10, label(a), 28, WHITE))
        out.append(_text(cx + 260, cy + 10, label(b2), 28, WHITE))
        return "".join(out)
    return ""


def year(d: dict, symbol_of) -> str:
    """A year: twelve months side by side, each festival a small symbol in its
    month – every religion the same size – and under them the celebrations
    with no fixed date, so every tradition is on the page."""
    undated = d.get("undated") or []
    x0, y0, w = 40, 150, (WIDTH - 80) / 12
    h = HEIGHT - 200 - (70 if undated else 0)
    out = []
    for i, name in enumerate(d["months"]):
        x = x0 + i * w
        out.append(f'<rect x="{x + 3:.0f}" y="{y0}" width="{w - 6:.0f}" height="{h}" rx="14" fill="{CARD}" '
                   f'stroke="{LINE}" stroke-width="2"/>')
        out.append(_text(x + w / 2, y0 + 30, name[:3], 20, DIM))
        here = [m for m in d["marks"] if m["month"] == i + 1]
        for j, m in enumerate(here):
            cy = y0 + 76 + j * 90
            out.append(symbol(symbol_of(m["religion"]), x + w / 2, cy, 22))
            words = m["label"].split(" ", 1) if len(m["label"]) > 9 else [m["label"]]
            for k, part in enumerate(words):
                out.append(_text(x + w / 2, cy + 42 + k * 15, part, 13, WHITE, bold=False))
    if undated:
        y = y0 + h + 14
        out.append(f'<rect x="{x0 + 3}" y="{y}" width="{WIDTH - 86}" height="52" rx="14" fill="{CARD}" '
                   f'stroke="{LINE}" stroke-width="2"/>')
        out.append(symbol(symbol_of(undated[0]["religion"]), x0 + 36, y + 26, 18))
        out.append(f'<text x="{x0 + 66}" y="{y + 33}" {FONT} font-size="19" fill="{WHITE}">'
                   f'{escape(d.get("undated_text", ""))}</text>')
    return "".join(out)


def svg(b: dict, label, symbol_of, unreviewed: str = "") -> str:
    """teacher-core's board, the picture in a strip under it when the problem
    has one, and a small "not reviewed yet" line at the bottom."""
    extra = picture(b, label, symbol_of)
    note = (f'<text x="{WIDTH - 36}" y="{HEIGHT - 8}" {FONT} font-size="15" fill="{DIM}" '
            f'fill-opacity="0.8" text-anchor="end">{escape(unreviewed)}</text>') if unreviewed else ""
    if (b.get("drawing") or {}).get("scene") == "year":
        page = core.svg({"title": b.get("title"), "lines": []}, WIDTH, HEIGHT)
        return page.replace("</svg>", year(b["drawing"], symbol_of) + note + "</svg>")
    if not extra:
        return core.svg(b, WIDTH, HEIGHT).replace("</svg>", note + "</svg>")
    top = core.svg(b, WIDTH, HEIGHT - STRIP)
    # the same board on a taller page, the picture in the strip below it
    top = top.replace(f'viewBox="0 0 {WIDTH} {HEIGHT - STRIP}">', f'viewBox="0 0 {WIDTH} {HEIGHT}">', 1)
    top = top.replace(f'<rect width="{WIDTH}" height="{HEIGHT - STRIP}" fill="{BG}"/>',
                      f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>', 1)
    return top.replace("</svg>", extra + note + "</svg>")
