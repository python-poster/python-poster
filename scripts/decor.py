"""Header, footer and section furniture shared by all posters."""
from posterlib import (GREY, INK, MARGIN, LayoutError, PAGE_H, PAGE_W, RULE, Path_, Rect, Run, Text, advance, mix)

HEADER_H = 372
CC0_TEXT = ("To the extent possible under law, the authors have waived all copyright and related "
            "or neighbouring rights to these posters.  ")
CC0_NAME = "CC0 1.0 Universal: creativecommons.org/publicdomain/zero/1.0/"
WHITE = "#ffffff"


def label(x, y, s, size, font="r", color=WHITE, anchor="start"):
    w = advance(s, font) * size
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    return Text([(x, y, [Run(s, font, size, color)])])


def page(poster, th, releases):
    m = poster.meta
    history = bool(poster.sections[0].version)
    soft = mix(th.accent, WHITE, .80)
    out = [Rect(0, 0, PAGE_W, PAGE_H, WHITE), Rect(0, 0, PAGE_W, HEADER_H, th.accent)]
    out.append(label(MARGIN - 6, 215, m["title"], 200, "h"))
    out.append(label(MARGIN, 305, m["sub"], 50, "r", soft))
    right = PAGE_W - MARGIN
    if history:
        timeline(out, poster, th, releases, right)
    else:
        size = min(128, 2050 / advance(m["hero"], "m"))
        out.append(label(right, 190, m["hero"], size, "m", mix(th.accent, WHITE, .62), "end"))
        out.append(label(right, 305, f"Python 3.15  ·  {int(m['num']):02d} of 15", 50, "b", WHITE, "end"))
    y = PAGE_H - 40
    out.append(Path_([(MARGIN, y - 34), (right, y - 34)], RULE, 1.5))
    left = label(MARGIN, y, "In examples:  # → shows the result,  # ! shows the exception raised.   "
                     "Python 3.15, December 2026.  Source: docs.python.org.  Unofficial; not affiliated with the PSF.", 22, "r", GREY)
    right_note = label(right, y, ("Version history" if history else "Language reference")
                       + f"  ·  {m['title']}  ·  Set in IBM Plex (SIL OFL)", 22, "r", GREY, "end")
    out += [left, right_note, cc0(left, right_note, y)]
    return out


def cc0(left, right_note, y, size=22):
    """The public-domain dedication, centred in the gap between the two footer notes."""
    start = left.lines[0][0] + sum(r.w for r in left.lines[0][2])
    end = right_note.lines[0][0]
    runs = [Run(CC0_TEXT, "r", size, GREY), Run(CC0_NAME, "b", size, GREY)]
    width = sum(r.w for r in runs)
    if width > end - start - 2 * 60:
        raise LayoutError("the CC0 statement does not fit in the footer")
    return Text([((start + end - width) / 2, y, runs)])


def timeline(out, poster, th, releases, right):
    """Every 3.x release on a time axis (labels kept apart), this poster's highlighted."""
    here = {s.version for s in poster.sections}
    x0, x1, y = 2500, right - 40, 190
    t0, t1 = releases[0][2], releases[-1][2]
    pos = lambda t: x0 + (x1 - x0) * (t - t0) / (t1 - t0)
    dim = mix(th.accent, WHITE, .55)
    out.append(Path_([(x0, y), (x1, y)], dim, 5))
    x = -1e9
    for v, date, t in releases:
        x, on = max(pos(t), x + 124), v in here
        r = 25 if on else 12
        out.append(Rect(x - r, y - r, 2 * r, 2 * r, WHITE if on else dim, r=r))
        out.append(label(x, y - 46, v, 58 if on else 38, "h" if on else "c", WHITE if on else dim, "middle"))
        out.append(label(x, y + 66, date[-4:], 32, "c" if on else "r", WHITE if on else dim, "middle"))
    out.append(label(right, 325, f"Version history  ·  {poster.meta['num']} of 5", 44, "b", WHITE, "end"))


def section_head(s, x, y, w, th):
    big = 210
    vw = advance(s.version, "h") * big
    out = [Rect(x, y - 8, w, 214, th.tint, r=10),
           label(x + 26, y + 168, s.version, big, "h", th.accent)]
    tx = x + 26 + vw + 34
    room = w - (tx - x) - 24
    out.append(label(tx, y + 62, s.date, min(40, room / advance(s.date, "c")), "c", GREY))
    size, words = 40, s.tag.split()
    while True:
        lines, cur = [], ""
        for word in words:
            if advance((cur + " " + word).strip(), "b") * size > room and cur:
                lines.append(cur)
                cur = word
            else:
                cur = (cur + " " + word).strip()
        lines.append(cur)
        if (len(lines) <= 3 and len(lines) * size * 1.15 < 112
                and all(advance(q, "b") * size <= room for q in lines)) or size < 16:
            break
        size -= 1
    out.append(Text([(tx, y + 72 + size * 1.12 * (i + 1), [Run(q, "b", size, INK)])
                     for i, q in enumerate(lines)]))
    return out
