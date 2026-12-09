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
* the world: Pew Research Center's six regions (drawn from Natural Earth's
  public-domain map, worldmap.json), shaded by where a group lives, or with
  the symbols of the big groups in each region; people without a religion
  have an empty dashed circle

Every religion and worldview is drawn the same way: the same size, the same
white line on the same tile. A small line at the bottom says that the texts
are not reviewed yet.

The board knows no language: ``label(id)`` gives the words for a tile.
"""
import json
import math
from html import escape
from os.path import dirname, join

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
    if name == "unaffiliated":
        # no religion: an empty circle, dashed – like the dashed outline where there is no building
        return (f'<circle cx="{cx}" cy="{cy}" r="{r * 0.8:.1f}" {ink} '
                f'stroke-dasharray="{r * 0.3:.1f} {r * 0.22:.1f}"/>')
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
    if name == "khanda":
        # a double-edged sword, a ring round it, a curved sword on each side
        return (f'<path d="M{cx} {cy - r} V{cy + r * 0.55} M{cx - r * 0.12} {cy + r * 0.55} H{cx + r * 0.12}" '
                f'{INK} stroke-width="{w * 1.3:.1f}"/>'
                f'<circle cx="{cx}" cy="{cy - r * 0.05:.1f}" r="{r * 0.45:.1f}" {ink}/>'
                f'<path d="M{cx + r * 0.3:.1f} {cy + r * 0.95:.1f} C{cx - r * 1.0:.1f} {cy + r * 0.5:.1f} '
                f'{cx - r * 1.0:.1f} {cy - r * 0.4:.1f} {cx - r * 0.55:.1f} {cy - r * 0.75:.1f} '
                f'M{cx - r * 0.3:.1f} {cy + r * 0.95:.1f} C{cx + r * 1.0:.1f} {cy + r * 0.5:.1f} '
                f'{cx + r * 1.0:.1f} {cy - r * 0.4:.1f} {cx + r * 0.55:.1f} {cy - r * 0.75:.1f}" {ink}/>')
    if name == "nine_star":
        pts = " ".join(f"{cx + (r if i % 2 == 0 else r * 0.62) * math.sin(math.radians(i * 20)):.1f},"
                       f"{cy - (r if i % 2 == 0 else r * 0.62) * math.cos(math.radians(i * 20)):.1f}"
                       for i in range(18))
        return f'<polygon points="{pts}" {ink}/>'
    if name == "yin_yang":
        rr = r * 0.9
        return (f'<circle cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="#ffffff"/>'
                f'<path d="M{cx} {cy - rr:.1f} A{rr:.1f} {rr:.1f} 0 0 0 {cx} {cy + rr:.1f} '
                f'A{rr / 2:.1f} {rr / 2:.1f} 0 0 0 {cx} {cy} A{rr / 2:.1f} {rr / 2:.1f} 0 0 1 {cx} {cy - rr:.1f} Z" '
                f'fill="{CARD}"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="none" stroke="#ffffff" stroke-width="{w * 0.6:.1f}"/>'
                f'<circle cx="{cx}" cy="{cy - rr / 2:.1f}" r="{rr * 0.14:.1f}" fill="#ffffff"/>'
                f'<circle cx="{cx}" cy="{cy + rr / 2:.1f}" r="{rr * 0.14:.1f}" fill="{CARD}"/>')
    if name == "torii":
        return (f'<path d="M{cx - r} {cy - r * 0.7:.1f} Q{cx} {cy - r * 0.95:.1f} {cx + r} {cy - r * 0.7:.1f} '
                f'M{cx - r * 0.75:.1f} {cy - r * 0.35:.1f} H{cx + r * 0.75:.1f} '
                f'M{cx - r * 0.55:.1f} {cy - r * 0.78:.1f} V{cy + r} M{cx + r * 0.55:.1f} {cy - r * 0.78:.1f} '
                f'V{cy + r}" {ink}/>')
    if name == "mjolnir":
        return (f'<path d="M{cx - r * 0.75:.1f} {cy - r * 0.75:.1f} H{cx + r * 0.75:.1f} L{cx + r * 0.6:.1f} '
                f'{cy - r * 0.15:.1f} H{cx - r * 0.6:.1f} Z" fill="#ffffff"/>'
                f'<path d="M{cx} {cy - r * 0.15:.1f} V{cy + r * 0.85:.1f}" {INK} stroke-width="{w * 1.4:.1f}"/>'
                f'<circle cx="{cx}" cy="{cy + r * 0.92:.1f}" r="{w * 0.9:.1f}" fill="#ffffff"/>')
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
    if name == "gurdwara":
        return (f'<path d="M{x0 + w * 0.05} {base} V{base - h * 0.35} H{x1 - w * 0.25} V{base}" {ink}/>'
                f'<path d="M{cx - w * 0.3} {base - h * 0.35} C{cx - w * 0.3} {base - h * 0.62} {cx - w * 0.1} '
                f'{base - h * 0.65} {cx - w * 0.1} {base - h * 0.78} C{cx - w * 0.1} {base - h * 0.65} {cx + w * 0.1} '
                f'{base - h * 0.62} {cx + w * 0.1} {base - h * 0.35}" {ink}/>'
                f'<path d="M{cx - w * 0.1} {base - h * 0.78} V{base - h * 0.86}" {ink}/>'
                f'<path d="M{cx - w * 0.2} {base} V{base - h * 0.18} H{cx} V{base}" {ink}/>'
                f'<path d="M{x1 - w * 0.08} {base} V{top} M{x1 - w * 0.08} {top} L{x1 + w * 0.08} {top + h * 0.07} '
                f'L{x1 - w * 0.08} {top + h * 0.14}" {ink}/>')
    if name == "house_of_worship":
        return (f'<path d="M{x0 + w * 0.05} {base} H{x1 - w * 0.05} M{x0 + w * 0.12} {base} V{base - h * 0.35} '
                f'H{x1 - w * 0.12} V{base}" {ink}/>'
                f'<path d="M{x0 + w * 0.12} {base - h * 0.35} Q{cx} {top - h * 0.12} {x1 - w * 0.12} {base - h * 0.35}" {ink}/>'
                + "".join(f'<path d="M{x0 + w * (0.12 + 0.19 * i)} {base} V{base - h * 0.35}" {ink}/>'
                          for i in range(1, 4)))
    if name == "chinese_temple":
        return (f'<path d="M{x0 + w * 0.15} {base} V{base - h * 0.35} H{x1 - w * 0.15} V{base}" {ink}/>'
                f'<path d="M{x0 - w * 0.02} {base - h * 0.32} Q{x0 + w * 0.1} {base - h * 0.42} {cx - w * 0.3} '
                f'{base - h * 0.45} H{cx + w * 0.3} Q{x1 - w * 0.1} {base - h * 0.42} {x1 + w * 0.02} '
                f'{base - h * 0.32}" {ink}/>'
                f'<path d="M{cx - w * 0.28} {base - h * 0.45} V{base - h * 0.62} H{cx + w * 0.28} V{base - h * 0.45}" {ink}/>'
                f'<path d="M{x0 + w * 0.08} {base - h * 0.6} Q{x0 + w * 0.2} {base - h * 0.7} {cx - w * 0.2} '
                f'{base - h * 0.74} H{cx + w * 0.2} Q{x1 - w * 0.2} {base - h * 0.7} {x1 - w * 0.08} '
                f'{base - h * 0.6}" {ink}/>'
                f'<path d="M{cx - w * 0.1} {base} V{base - h * 0.2} H{cx + w * 0.1} V{base}" {ink}/>')
    if name == "shrine":
        return (f'<path d="M{x0} {top + h * 0.12} Q{cx} {top - h * 0.02} {x1} {top + h * 0.12} '
                f'M{x0 + w * 0.12} {top + h * 0.3} H{x1 - w * 0.12} '
                f'M{x0 + w * 0.2} {top + h * 0.08} V{base} M{x1 - w * 0.2} {top + h * 0.08} V{base}" {ink}/>'
                f'<path d="M{cx - w * 0.18} {base} V{base - h * 0.3} H{cx + w * 0.18} V{base} '
                f'M{cx - w * 0.24} {base - h * 0.3} L{cx} {base - h * 0.45} L{cx + w * 0.24} {base - h * 0.3}" {ink}/>')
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
            # a long name ("Africa south of the Sahara") in smaller letters, on more lines
            from textwrap import wrap
            words = label(rid)
            size = 30 if len(words) * 16 < w else 21
            longest = max((len(word) for word in words.split()), default=1)
            size = min(size, int((w - 16) / (longest * 0.62)))      # every word fits whole
            rows = wrap(words, max(longest, int(w / (size * 0.6)))) or [""]
            for k, row in enumerate(rows):
                out.append(_text(x + w / 2, y + h / 2 + 10 + (k - (len(rows) - 1) / 2) * size * 1.15, row, size,
                                 ACCENT if on else WHITE))
    return "".join(out)


def picture(b: dict, label, symbol_of, pct=str) -> str:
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
    if scene == "timeline":
        # two cards on a line, the oldest to the left once the years are said
        from textwrap import wrap
        y0, x0, x1 = y + 80, 230, WIDTH - 230
        out = [f'<path d="M{x0 - 120} {y0} H{x1 + 120}" stroke="{LINE}" stroke-width="6" stroke-linecap="round"/>']
        ids, years = [d["a"], d["b"]], d.get("years") or [0, 0]
        known = _revealed(b)
        order = sorted(range(2), key=lambda i: years[i]) if known else [0, 1]
        for slot, i in enumerate(order):
            x = x0 + slot * (x1 - x0)
            on = known and ids[i] == d.get("answer")
            out.append(f'<circle cx="{x}" cy="{y0}" r="14" fill="{ACCENT if on else DIM}"/>')
            rows = wrap(label(ids[i]), 26)[:3]
            for k, row in enumerate(rows):
                out.append(_text(x, y0 - 22 - (len(rows) - 1 - k) * 22, row, 19, ACCENT if on else WHITE))
            if known:
                yr = years[i]
                out.append(_text(x, y0 + 50, f"{abs(yr)} {label('bce')}" if yr < 0 else str(yr), 26,
                                 ACCENT if on else DIM))
        return "".join(out)
    if scene == "world":
        # a small map to the left – lit up once the answer is said – and the choices
        w = 400
        known = _revealed(b)
        mapped = shaded(40, y + 2, w, d["shares"], pct, 0) if known else world_map(40, y + 2, w, {})
        return mapped + _tiles(d["tiles"], 40 + w + 20, WIDTH - 40, y, label, lit)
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


# ---- the world ---------------------------------------------------------------------

with open(join(dirname(__file__), "worldmap.json"), encoding="utf-8") as _f:
    WORLD = {k: v for k, v in json.load(_f).items() if not k.startswith("_")}
#: where to write in each region, in the map's degrees (x = lon + 180, y = 84 - lat)
ANCHOR = {"north_america": (80, 36), "latin_america": (122, 96), "europe": (205, 30),
          "middle_east": (203, 58), "sub_saharan_africa": (203, 90), "asia_pacific": (283, 54)}
MAP_W, MAP_H = 360, 140


def world_map(x: float, y: float, w: float, fills: dict, stroke=LINE) -> str:
    """The six regions at (x, y), ``w`` wide: ``fills`` {region: (colour, opacity)}."""
    k = w / MAP_W
    out = [f'<clipPath id="world"><rect width="{MAP_W}" height="{MAP_H}"/></clipPath>',
           f'<g transform="translate({x:.0f},{y:.0f}) scale({k:.4f})" clip-path="url(#world)" '
           f'stroke="{stroke}" stroke-width="{1.4 / k:.2f}" stroke-linejoin="round">']
    for region, d in WORLD.items():
        colour, opacity = fills.get(region, (CARD, 1))
        out.append(f'<path d="{d}" fill="{colour}" fill-opacity="{opacity:.2f}"/>')
    out.append("</g>")
    return "".join(out)


def _at(x, y, w, region):
    ax, ay = ANCHOR[region]
    return x + ax * w / MAP_W, y + ay * w / MAP_W


def shaded(x, y, w, shares: dict, pct, size=20) -> str:
    """Each region lit by its share of a group's people, the share written on it
    (not on a small map, ``size`` 0, where the shares are said instead)."""
    top = max(shares.values()) or 1
    fills = {r: (ACCENT, 0.12 + 0.88 * v / top) for r, v in shares.items()}
    out = [world_map(x, y, w, fills)]
    for region, v in shares.items():
        if size and v >= 0.5:
            cx, cy = _at(x, y, w, region)
            out.append(_text(cx, cy + size / 3, pct(v), size, BG if v / top > 0.55 else WHITE))
    return "".join(out)


def overview(x, y, w, regions: dict, symbol_of, label, at_least=20) -> str:
    """Each region with the symbols of its big groups (at least ``at_least`` %),
    biggest first – every symbol the same size – and what the symbols are."""
    out = [world_map(x, y, w, {r: (DIM, 0.3) for r in regions})]
    r = w / 46
    shown = []
    for region, comp in regions.items():
        big = sorted((g for g, v in comp.items() if v >= at_least and g != "other"), key=lambda g: -comp[g])
        cx, cy = _at(x, y, w, region)
        x0 = cx - (len(big) - 1) * r * 1.25
        for i, g in enumerate(big):
            gx = x0 + i * r * 2.5
            out.append(f'<circle cx="{gx:.0f}" cy="{cy:.0f}" r="{r * 1.15:.0f}" fill="{BG}" fill-opacity="0.85"/>')
            out.append(symbol(symbol_of(g), gx, cy, r * 0.8))
            shown += [g] if g not in shown else []
    # the key, under the map
    ky = y + w * MAP_H / MAP_W + 34
    widths = [48 + len(label(g)) * 10.5 for g in shown]
    kx = x + max(0, (w - sum(widths)) / 2)
    for g, kw in zip(shown, widths):
        out.append(symbol(symbol_of(g), kx + 16, ky, 13))
        out.append(f'<text x="{kx + 38:.0f}" y="{ky + 7:.0f}" {FONT} font-size="19" fill="{WHITE}">'
                   f'{escape(label(g))}</text>')
        kx += kw
    return "".join(out)


def world_page(d: dict, symbol_of, pct, label) -> str:
    """The world on a whole page: shaded for one group, or the big groups in each region."""
    x, y, w = 40, 140, WIDTH - 80
    body = (shaded(x, y, w, d["shares"], pct, 24) if d.get("shares")
            else overview(x, y, w, d["regions"], symbol_of, label))
    source = (f'<text x="{x}" y="{HEIGHT - 36}" {FONT} font-size="16" fill="{DIM}">'
              f'{escape(d.get("source", ""))}</text>')
    return body + source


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
        # a busy month gets smaller marks, so every festival fits
        step = min(90, (h - 70) / max(len(here), 1))
        size = 22 if step >= 80 else 15
        for j, m in enumerate(here):
            cy = y0 + 60 + size + j * step
            out.append(symbol(symbol_of(m["religion"]), x + w / 2, cy, size))
            words = m["label"].split(" ", 1) if len(m["label"]) > 9 else [m["label"]]
            for k, part in enumerate(words if step >= 80 else [m["label"][:12]]):
                font = (13 if step >= 80 else 11) if len(part) <= 10 else 9
                out.append(_text(x + w / 2, cy + size + 18 + k * 15, part, font, WHITE, bold=False))
    if undated:
        y = y0 + h + 14
        out.append(f'<rect x="{x0 + 3}" y="{y}" width="{WIDTH - 86}" height="52" rx="14" fill="{CARD}" '
                   f'stroke="{LINE}" stroke-width="2"/>')
        out.append(symbol(symbol_of(undated[0]["religion"]), x0 + 36, y + 26, 18))
        out.append(f'<text x="{x0 + 66}" y="{y + 33}" {FONT} font-size="19" fill="{WHITE}">'
                   f'{escape(d.get("undated_text", ""))}</text>')
    return "".join(out)


def svg(b: dict, label, symbol_of, unreviewed: str = "", pct=str) -> str:
    """teacher-core's board, the picture in a strip under it when the problem
    has one, and a small "not reviewed yet" line at the bottom."""
    extra = picture(b, label, symbol_of, pct)
    note = (f'<text x="{WIDTH - 36}" y="{HEIGHT - 8}" {FONT} font-size="15" fill="{DIM}" '
            f'fill-opacity="0.8" text-anchor="end">{escape(unreviewed)}</text>') if unreviewed else ""
    if (b.get("drawing") or {}).get("scene") == "year":
        page = core.svg({"title": b.get("title"), "lines": []}, WIDTH, HEIGHT)
        return page.replace("</svg>", year(b["drawing"], symbol_of) + note + "</svg>")
    if (b.get("drawing") or {}).get("scene") == "world_page":
        page = core.svg({"title": b.get("title"), "lines": []}, WIDTH, HEIGHT)
        return page.replace("</svg>", world_page(b["drawing"], symbol_of, pct, label) + note + "</svg>")
    if not extra:
        return core.svg(b, WIDTH, HEIGHT).replace("</svg>", note + "</svg>")
    top = core.svg(b, WIDTH, HEIGHT - STRIP)
    # the same board on a taller page, the picture in the strip below it
    top = top.replace(f'viewBox="0 0 {WIDTH} {HEIGHT - STRIP}">', f'viewBox="0 0 {WIDTH} {HEIGHT}">', 1)
    top = top.replace(f'<rect width="{WIDTH}" height="{HEIGHT - STRIP}" fill="{BG}"/>',
                      f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>', 1)
    return top.replace("</svg>", extra + note + "</svg>")
