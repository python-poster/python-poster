"""Layout engine + SVG / PDF back ends for the Python poster set.

Content (Markdown-like text) -> panels -> balanced columns -> display list
-> SVG (real <text>) and PDF (real text operators, fully embedded fonts).
Both back ends consume the same display list, so they match each other.
"""
from __future__ import annotations

import base64
import functools
import html
import re
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf
from pygments.lexers import PythonLexer
from pygments.token import Comment, Keyword, Name, Number, Operator, String

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "fonts"
PAGE_W, PAGE_H = 72 * 72, 48 * 72          # 6 ft x 4 ft in points

# key -> (file stem, CSS family, CSS weight, generic fallback)
FONTS = {
    "r": ("IBMPlexSans-Regular", "IBM Plex Sans", 400, "sans-serif"),
    "b": ("IBMPlexSans-SemiBold", "IBM Plex Sans", 600, "sans-serif"),
    "h": ("IBMPlexSansCondensed-Bold", "IBM Plex Sans Condensed", 700, "sans-serif"),
    "c": ("IBMPlexSansCondensed-SemiBold", "IBM Plex Sans Condensed", 600, "sans-serif"),
    "m": ("IBMPlexMono-Regular", "IBM Plex Mono", 400, "monospace"),
    "n": ("IBMPlexMono-SemiBold", "IBM Plex Mono", 600, "monospace"),
}
CC0_URL = "https://creativecommons.org/publicdomain/zero/1.0/"
INK, GREY, RULE = "#16202a", "#56626e", "#c9d0d7"
STRING, NUMBER, RESULT = "#8a4400", "#7a2a8c", "#0a6b43"

_font = {k: pymupdf.Font(fontfile=str(FONT_DIR / f"{v[0]}.ttf")) for k, v in FONTS.items()}


class LayoutError(Exception):
    """Content does not fit, or uses a glyph the fonts do not have."""


class CodeTooWide(LayoutError):
    """A code line would have to shrink too far at this body size."""


@functools.cache
def _glyph(key: str, ch: str) -> tuple[int, float]:
    gid = _font[key].has_glyph(ord(ch))
    if not gid:
        raise LayoutError(f"font {FONTS[key][0]} has no glyph for {ch!r} (U+{ord(ch):04X})")
    return gid, _font[key].glyph_advance(ord(ch))


@functools.cache
def advance(text: str, key: str) -> float:
    """Width of text at size 1."""
    return sum(_glyph(key, c)[1] for c in text)


def mix(a: str, b: str, t: float) -> str:
    """Blend colour a towards b by t (0..1)."""
    pa, pb = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


# ---------------------------------------------------------------- display list
@dataclass
class Run:
    text: str
    font: str
    size: float
    color: str

    @property
    def w(self):
        return advance(self.text, self.font) * self.size


@dataclass
class Text:
    """One editable text object: lines of (x, baseline_y, runs)."""
    lines: list


@dataclass
class Rect:
    x: float
    y: float
    w: float
    h: float
    fill: str | None
    stroke: str | None = None
    sw: float = 0
    r: float = 0


@dataclass
class Path_:
    pts: list
    stroke: str | None = None
    sw: float = 0
    fill: str | None = None
    dash: float = 0
    close: bool = False


# --------------------------------------------------------------- SVG back end
def _n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def to_svg(items, title, desc) -> str:
    css = []
    for stem, fam, wt, _ in FONTS.values():
        data = base64.b64encode((FONT_DIR / f"{stem}.woff2").read_bytes()).decode()
        css.append(f"@font-face{{font-family:'{fam}';font-weight:{wt};"
                   f"src:local('{stem}'),url(data:font/woff2;base64,{data}) format('woff2')}}")
    css.append("text{white-space:pre;font-kerning:none;font-variant-ligatures:none}")
    o = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<svg xmlns="http://www.w3.org/2000/svg" '
         f'width="72in" height="48in" viewBox="0 0 {PAGE_W} {PAGE_H}">',
         f"<title>{html.escape(title)}</title><desc>{html.escape(desc)}</desc>",
         '<metadata><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
         'xmlns:cc="http://creativecommons.org/ns#"><cc:Work rdf:about="">'
         f'<cc:license rdf:resource="{CC0_URL}"/></cc:Work></rdf:RDF></metadata>',
         "<style>" + "\n".join(css) + "</style>"]

    def attrs(r: Run):
        _, fam, wt, gen = FONTS[r.font]
        return (f'font-family="\'{fam}\', {gen}" font-weight="{wt}" '
                f'font-size="{_n(r.size)}" fill="{r.color}"')

    for it in items:
        if isinstance(it, Rect):
            s = f'<rect x="{_n(it.x)}" y="{_n(it.y)}" width="{_n(it.w)}" height="{_n(it.h)}"'
            if it.r:
                s += f' rx="{_n(it.r)}"'
            s += f' fill="{it.fill or "none"}"'
            if it.stroke:
                s += f' stroke="{it.stroke}" stroke-width="{_n(it.sw)}"'
            o.append(s + "/>")
        elif isinstance(it, Path_):
            d = "M" + "L".join(f"{_n(x)} {_n(y)}" for x, y in it.pts) + ("Z" if it.close else "")
            s = f'<path d="{d}" fill="{it.fill or "none"}"'
            if it.stroke:
                s += f' stroke="{it.stroke}" stroke-width="{_n(it.sw)}"'
            if it.dash:
                s += f' stroke-dasharray="{_n(it.dash)}"'
            o.append(s + "/>")
        else:
            first = next((r for _, _, runs in it.lines for r in runs), None)
            if first is None:
                continue
            base = attrs(first)
            # no sodipodi:role="line" here: it makes Inkscape ignore the x and y of each line
            o.append(f'<text xml:space="preserve" {base}>')
            for x, y, runs in it.lines:
                body = "".join(
                    html.escape(r.text, quote=False) if attrs(r) == base
                    else f"<tspan {attrs(r)}>{html.escape(r.text, quote=False)}</tspan>"
                    for r in runs)
                o[-1] += f'<tspan x="{_n(x)}" y="{_n(y)}">{body}</tspan>'
            o[-1] += "</text>"
    o.append("</svg>\n")
    return "\n".join(o)


# --------------------------------------------------------------- PDF back end
def _rgb(c):
    return " ".join(f"{int(c[i:i + 2], 16) / 255:.4g}" for i in (1, 3, 5))


def to_pdf(items, path, title, desc):
    doc = pymupdf.open()
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    for key, (stem, *_) in FONTS.items():   # embeds the complete font, not a subset
        page.insert_font(fontname=f"F{key}", fontfile=str(FONT_DIR / f"{stem}.ttf"))
    o = []

    def paint(it):
        op = {(1, 1): "B", (1, 0): "f", (0, 1): "S", (0, 0): "n"}[bool(it.fill), bool(it.stroke)]
        return op

    for it in items:
        if isinstance(it, (Rect, Path_)):
            o.append("q 1 J 1 j")
            if it.fill:
                o.append(_rgb(it.fill) + " rg")
            if it.stroke:
                o.append(f"{_rgb(it.stroke)} RG {it.sw:.2f} w")
        if isinstance(it, Rect):
            x, y, w, h = it.x, PAGE_H - it.y - it.h, it.w, it.h
            r = min(it.r, w / 2, h / 2)
            if not r:
                o.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re")
            else:
                k = r * 0.4477
                a, b = x + w, y + h
                for op, *p in (("m", x + r, y), ("l", a - r, y), ("c", a - k, y, a, y + k, a, y + r),
                               ("l", a, b - r), ("c", a, b - k, a - k, b, a - r, b), ("l", x + r, b),
                               ("c", x + k, b, x, b - k, x, b - r), ("l", x, y + r),
                               ("c", x, y + k, x + k, y, x + r, y)):
                    o.append(" ".join(f"{v:.2f}" for v in p) + " " + op)
            o.append(paint(it) + " Q")
        elif isinstance(it, Path_):
            if it.dash:
                o.append(f"0 J [{it.dash:.2f}] 0 d")
            for i, (x, y) in enumerate(it.pts):
                o.append(f"{x:.2f} {PAGE_H - y:.2f} {'l' if i else 'm'}")
            if it.close:
                o.append("h")
            o.append(paint(it) + " Q")
        else:
            o.append("BT")
            for x, y, runs in it.lines:
                o.append(f"1 0 0 1 {x:.2f} {PAGE_H - y:.2f} Tm")
                for r in runs:
                    gids = "".join(f"{_glyph(r.font, c)[0]:04x}" for c in r.text)
                    o.append(f"/F{r.font} {r.size:.2f} Tf {_rgb(r.color)} rg <{gids}> Tj")
            o.append("ET")
    xref = doc.get_new_xref()
    doc.update_object(xref, "<<>>")
    doc.update_stream(xref, "\n".join(o).encode("ascii"))
    page.set_contents(xref)
    doc.set_metadata({"title": title, "subject": desc, "creator": "python-poster",
                      "keywords": f"CC0 1.0 Universal, public domain, {CC0_URL}"})
    doc.save(path, garbage=3, deflate=True, deflate_fonts=True)
    doc.close()


def to_png(pdf, path, dpi):
    doc = pymupdf.open(pdf)
    pix = doc[0].get_pixmap(dpi=dpi, alpha=False)
    pix.set_dpi(dpi, dpi)
    pix.save(path)
    doc.close()


# -------------------------------------------------------------- rich text
@dataclass
class Theme:
    accent: str

    def __post_init__(self):
        self.tint = mix(self.accent, "#ffffff", 0.925)
        self.mid = mix(self.accent, "#ffffff", 0.72)
        self.dark = mix(self.accent, "#000000", 0.35)


def inline(s, size, theme, color=INK, base="r"):
    """Parse `code` and **bold** into runs."""
    out = []
    for part in re.split(r"(``.+?``|`[^`]+`|\*\*.+?\*\*)", s):
        if not part:
            continue
        if part.startswith("``"):
            out.append(Run(part[2:-2].strip(), "m", size * .94, theme.dark))
        elif part[0] == "`" and len(part) > 2:
            out.append(Run(part[1:-1], "m", size * .94, theme.dark))
        elif part.startswith("**") and len(part) > 4:
            out.append(Run(part[2:-2], "b", size, color))
        else:
            out.append(Run(part, base, size, color))
    return out


def split_token(r, width):
    for piece in re.split(r"(?<=[._(,])(?!\)|$)", r.text):
        c = Run(piece, r.font, r.size, r.color)
        yield from [c] if c.w <= width else (Run(ch, r.font, r.size, r.color) for ch in piece)


def wrap(runs, width):
    """Greedy line breaking over styled runs; returns a list of run lists."""
    words = [[]]                      # a word is a list of runs with no break inside
    for r in runs:
        for piece in re.split(r"( +)", r.text):
            if not piece:
                continue
            if piece.isspace():
                words.append(Run(piece, r.font, r.size, r.color))
                words.append([])
            else:
                words[-1].append(Run(piece, r.font, r.size, r.color))
    lines, cur, curw, space = [], [], 0.0, None
    for w in words:
        if isinstance(w, Run):
            space = w
            continue
        if not w:
            continue
        ww = sum(r.w for r in w)
        sw = space.w if space and cur else 0
        if cur and curw + sw + ww > width:
            lines.append(cur)
            cur, curw, sw = [], 0.0, 0
        if ww > width:                # split an over-long token, after . _ ( , if possible
            for r in w:
                for c in split_token(r, width):
                    if cur and curw + c.w > width:
                        lines.append(cur)
                        cur, curw = [], 0.0
                    cur.append(c)
                    curw += c.w
            space = None
            continue
        if sw:
            cur.append(space)
        cur += w
        curw += sw + ww
        space = None
    if cur:
        lines.append(cur)
    squash = lambda rs: "".join(r.text for r in rs).replace(" ", "")
    if squash(runs) != "".join(map(squash, lines)):
        raise LayoutError(f"line breaking lost text in {squash(runs)!r}")
    return [merge(ln) for ln in lines]


def merge(runs):
    out = []
    for r in runs:
        if out and (out[-1].font, out[-1].size, out[-1].color) == (r.font, r.size, r.color):
            out[-1] = Run(out[-1].text + r.text, r.font, r.size, r.color)
        else:
            out.append(r)
    return out


_lexer = PythonLexer(stripnl=False, ensurenl=False)


def highlight(src, lang, size, theme):
    """Return a list of run lists, one per source line."""
    if lang != "py":
        out = []
        for line in src.split("\n"):
            m = re.match(r"(.*?)(\s# .*|^# .*)?$", line)
            runs = [Run(m[1], "m", size, INK)] if m[1] else []
            if m[2]:
                runs.append(Run(m[2], "m", size, GREY))
            out.append(runs)
        return out
    lines, pos = [[]], 0
    for tok, val in _lexer.get_tokens(src):
        font, color = "m", INK
        if tok in Comment:
            color = RESULT if re.match(r"# (→|!)", val) else GREY
        elif tok in Keyword or tok in Operator.Word or (tok in Name and val == "lazy") or (
                val == "type" and not lines[-1] and re.match(r"type [A-Z]", src[pos:])):
            font, color = "n", theme.accent
        elif tok in String.Interpol:
            color = theme.dark
        elif tok in String:
            color = STRING
        elif tok in Number:
            color = NUMBER
        elif tok in Name.Function or tok in Name.Class:
            font = "n"
        elif tok in Name.Decorator:
            color = theme.accent
        pos += len(val)
        for i, piece in enumerate(val.split("\n")):
            if i:
                lines.append([])
            if piece:
                lines[-1].append(Run(piece, font, size, color))
    return [merge(ln) for ln in lines]


# -------------------------------------------------------------- blocks
LEAD = 1.34


class Block:
    gap = 0.55                        # space above, in em

    def layout(self, w, em, th):
        """Return (height, items) with the block placed at (0, 0)."""
        raise NotImplementedError


@dataclass
class Para(Block):
    text: str
    bullet: bool = False
    tight: bool = False

    def layout(self, w, em, th):
        ind = em * 0.95 if self.bullet else 0
        lines = wrap(inline(self.text, em, th), w - ind)
        t = [(ind, em * (1.0 + i * LEAD), ln) for i, ln in enumerate(lines)]
        items = [Text(t)]
        if self.bullet:
            items.insert(0, Rect(em * .1, em * .56, em * .34, em * .34, th.accent))
        return em * LEAD * len(lines), items


@dataclass
class Names(Block):
    text: str

    def layout(self, w, em, th):
        sz = em * .94
        runs = []
        for n in self.text.split():
            runs += [Run(n, "m", sz, th.dark), Run("  ", "m", sz, th.dark)]
        lines = wrap(runs, w)
        return em * LEAD * len(lines), [
            Text([(0, em * (1 + i * LEAD), ln) for i, ln in enumerate(lines)])]


@dataclass
class Sub(Block):
    text: str
    gap = 0.9

    def layout(self, w, em, th):
        lines = wrap([Run(self.text, "c", em * 1.2, INK)], w)
        return em * 1.45 * len(lines), [
            Text([(0, em * (1.12 + i * 1.45), ln) for i, ln in enumerate(lines)])]


def fit_code(src, limit):
    """Refit trailing comments so that lines stay within limit characters.

    First the gap before comments shrinks; a comment that still does not fit
    moves to its own line below the code.
    """
    lines = src.split("\n")
    if max(map(len, lines)) <= limit:
        return src
    parts = [re.match(r"(.*?\S)  +(# .*)$", ln) for ln in lines]
    ok = [len(m[1]) for m in parts if m and len(m[1]) + 2 + len(m[2]) <= limit]
    longest = max((len(m[2]) for m in parts if m and len(m[1]) + 2 + len(m[2]) <= limit), default=0)
    col = min(max(ok, default=0) + 2, 29, max(limit - longest, 0))
    out = []
    for ln, m in zip(lines, parts):
        if not m:
            out.append(ln)
        elif len(m[1]) + 2 + len(m[2]) <= limit:
            out.append(m[1].ljust(max(col, len(m[1]) + 2)) + m[2])
        else:
            out += [m[1], " " * (len(ln) - len(ln.lstrip())) + m[2]]
    return "\n".join(out)


@dataclass
class Code(Block):
    src: str
    lang: str = "py"
    where: str = ""

    def layout(self, w, em, th):
        pad = em * .6
        size = em * .92
        src = self.src
        if self.lang == "py":
            src = fit_code(src, int((w - 2 * pad) / (.6 * size * .88)))
        longest = max(len(x) for x in src.split("\n"))
        need = longest * .6 * size
        if need > w - 2 * pad:
            shrink = (w - 2 * pad) / need
            if shrink < .78:
                raise CodeTooWide(f"{self.where}: code line of {longest} chars is too long")
            size *= shrink
        lines = highlight(src, self.lang, size, th)
        lh = size * 1.36
        h = lh * len(lines) + pad * 1.5
        t = [(pad, pad * .75 + lh * i + size * 1.02, ln) for i, ln in enumerate(lines) if ln]
        return h, [Rect(0, 0, w, h, th.tint, r=em * .22), Text(t)]


@dataclass
class Table(Block):
    rows: list                        # (is_header, [cells])

    def cell(self, s, col, head, em, th):
        if head:
            return [Run(s, "c", em, GREY)]
        if col == 0 and s.startswith("~ "):      # "|~ term" sets a prose term in sans
            return [Run(s[1:].strip(), "b", em, INK)]
        if col == 0:
            return [Run(s.replace("`", ""), "n", em * .92, th.dark)]
        return inline(s, em, th)

    def layout(self, w, em, th):
        n = max(len(r) for _, r in self.rows)
        gap = em * .85
        rows = [(hd, [self.cell(c, i, hd, em, th) for i, c in enumerate(r)]) for hd, r in self.rows]
        nat = [max((sum(x.w for x in r[i]) for _, r in rows if i < len(r)), default=0) + 1
               for i in range(n)]
        avail = w - gap * (n - 1)
        if sum(nat) <= avail:
            widths = nat[:]
            widths[-1] += avail - sum(nat)
        else:                         # shrink the widest columns to a common cap
            lo, hi = 0.0, max(nat)
            for _ in range(40):
                cap = (lo + hi) / 2
                lo, hi = (cap, hi) if sum(min(x, cap) for x in nat) <= avail else (lo, cap)
            widths = [min(x, lo) for x in nat]
            if n == 2:                # first column: no wider than needed for whole names
                part = max((c.w for _, r in rows for x in r[0] for word in x.text.split(" ")
                            for c in split_token(Run(word, x.font, x.size, x.color), avail)),
                           default=0) + 1
                widths = [min(nat[0], max(avail * .46, min(part, avail * .62))), 0]
                widths[1] = avail - widths[0]
        y, items = 0.0, []
        for k, (hd, r) in enumerate(rows):
            x, hmax = 0.0, 0
            for i, runs in enumerate(r):
                lines = wrap(runs, widths[i] if i < len(r) - 1 else w - x) or [[]]
                items.append(Text([(x, y + em * (1.06 + j * 1.27), ln)
                                   for j, ln in enumerate(lines)]))
                hmax = max(hmax, len(lines))
                x += widths[i] + gap
            y += em * (1.27 * hmax + .2)
            if k < len(rows) - 1:
                items.append(Path_([(0, y - em * .02), (w, y - em * .02)],
                                   GREY if hd else RULE, 1.6 if hd else .9))
        return y, items


@dataclass
class Diagram(Block):
    name: str
    gap = 0.8

    def layout(self, w, em, th):
        import diagrams
        g = Canvas(w, em, th)
        h = getattr(diagrams, self.name)(g)
        return h, g.items


class Canvas:
    """Small drawing helper handed to the functions in diagrams.py."""

    def __init__(self, w, em, th):
        self.w, self.em, self.th, self.items = w, em, th, []

    def text(self, x, y, s, size=1.0, font="r", color=INK, anchor="start"):
        size *= self.em
        lines = s.split("\n")
        out = []
        for i, ln in enumerate(lines):
            lw = advance(ln, font) * size
            dx = {"start": 0, "middle": -lw / 2, "end": -lw}[anchor]
            out.append((x + dx, y + i * size * 1.22, [Run(ln, font, size, color)]))
        self.items.append(Text(out))

    def box(self, x, y, w, h, label="", fill=None, stroke=None, color=INK, font="c", size=1.0,
            r=.25, sub=None):
        self.items.append(Rect(x, y, w, h, fill or self.th.tint, stroke, 2 if stroke else 0,
                               r * self.em))
        if label:
            longest = max(advance(s, font) for s in label.split("\n")) * size * self.em
            if longest > w - .2 * self.em:
                size *= (w - .2 * self.em) / longest
            n = label.count("\n") + 1
            total = n * 1.22 * size + (1.05 * (sub.count("\n") + 1) if sub else 0)
            ty = y + h / 2 - total * self.em / 2 + size * self.em * .95
            self.text(x + w / 2, ty, label, size, font, color, "middle")
            if sub:
                s = .84
                sw = max(advance(q, "r") for q in sub.split("\n")) * s * self.em
                if sw > w - .2 * self.em:
                    s *= (w - .2 * self.em) / sw
                self.text(x + w / 2, ty + n * 1.22 * size * self.em, sub, s, "r", color, "middle")

    def line(self, *pts, color=None, sw=2.4, dash=0):
        self.items.append(Path_(list(pts), color or self.th.accent, sw, dash=dash))

    def arrow(self, *pts, color=None, sw=2.6, dash=0):
        color = color or self.th.accent
        (x0, y0), (x1, y1) = pts[-2:]
        d = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5 or 1
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        a = self.em * .48
        bx, by = x1 - ux * a, y1 - uy * a
        self.line(*pts[:-1], (bx, by), color=color, sw=sw, dash=dash)
        self.items.append(Path_([(x1, y1), (bx - uy * a * .5, by + ux * a * .5),
                                 (bx + uy * a * .5, by - ux * a * .5)], fill=color, close=True))


def shift(items, dx, dy):
    for it in items:
        if isinstance(it, Rect):
            it.x += dx
            it.y += dy
        elif isinstance(it, Path_):
            it.pts = [(x + dx, y + dy) for x, y in it.pts]
        else:
            it.lines = [(x + dx, y + dy, r) for x, y, r in it.lines]
    return items


# -------------------------------------------------------------- content parser
@dataclass
class Panel:
    title: str
    blocks: list = field(default_factory=list)


@dataclass
class Section:
    cols: int
    panels: list = field(default_factory=list)
    version: str = ""
    date: str = ""
    tag: str = ""


@dataclass
class Poster:
    slug: str
    meta: dict
    sections: list


def parse(path: Path) -> Poster:
    raw = path.read_text(encoding="utf-8")
    _, head, body = raw.split("---\n", 2)
    meta = dict(re.match(r"(\w+):\s*(.*)", ln).groups() for ln in head.strip().splitlines())
    sections, panel = [], None
    lines = body.split("\n")
    i = 0
    if not re.search(r"^# ", re.sub(r"^```.*?^```", "", body, flags=re.S | re.M), re.M):
        sections.append(Section(int(meta.get("cols", 5))))
    while i < len(lines):
        ln = lines[i]
        i += 1
        if not ln.strip():
            continue
        if ln.startswith("# "):       # "# 3.7 | date | tagline | columns"
            v, d, t, c = (x.strip() for x in ln[2:].split("|"))
            sections.append(Section(int(c), [], v, d, t))
        elif ln.startswith("## "):
            panel = Panel(ln[3:].strip())
            sections[-1].panels.append(panel)
        elif ln.startswith("### "):
            panel.blocks.append(Sub(ln[4:].strip()))
        elif ln.startswith("```"):
            lang = (ln[3:].split() or ["text"])[0]
            j = i
            while lines[j] != "```":
                j += 1
            panel.blocks.append(Code("\n".join(lines[i:j]), lang, f"{path.name}:{i + 1 + head.count(chr(10)) + 2}"))
            i = j + 1
        elif ln.startswith("@"):
            panel.blocks.append(Diagram(ln[1:].strip()))
        elif ln.startswith("|"):
            hd = ln.startswith("|=")
            row = (hd, [c.strip() for c in re.split(r"\s+::(?:\s+|$)", ln[2 if hd else 1:].strip())])
            if panel.blocks and isinstance(panel.blocks[-1], Table) and lines[i - 2].startswith("|"):
                panel.blocks[-1].rows.append(row)
            else:
                panel.blocks.append(Table([row]))
        elif ln.startswith("~ "):
            panel.blocks.append(Names(ln[2:]))
        elif ln.startswith("- "):
            panel.blocks.append(Para(ln[2:].strip(), bullet=True, tight=lines[i - 2].startswith("- ")))
        else:
            panel.blocks.append(Para(ln.strip()))
    return Poster(path.stem, meta, sections)


# -------------------------------------------------------------- page layout
MARGIN, COL_GAP = 120, 62
MIN_BODY, MAX_BODY = 22.0, 38.0       # pt; body text never goes below the minimum
PANEL_GAP = 1.75                      # em, between stacked panels


def panel_layout(p: Panel, w, em, th):
    """Return (height, title, title_height, title_items, [(gap_before, height, items)])."""
    title = wrap([Run(p.title, "h", em * 1.62, th.accent)], w)
    th_h = em * (.42 + 1.72 * len(title))
    head = [Rect(0, 0, w, 5, th.accent),
            Text([(0, em * (1.85 + 1.72 * i), ln) for i, ln in enumerate(title)])]
    parts = []
    for i, b in enumerate(p.blocks):
        gap = .42 if i == 0 else .12 if getattr(b, "tight", False) else b.gap
        h, items = b.layout(w, em, th)
        parts.append((gap * em, h, items))
    return th_h + sum(g + h for g, h, _ in parts), p.title, th_h, head, parts


def balance(hs, n, gap):
    """Assign panels to n columns in reading order, then even the columns out."""
    m = len(hs)
    if n == 1:
        return [list(range(m))]
    INF = float("inf")
    pre = [0.0]
    for h in hs:
        pre.append(pre[-1] + h + gap)
    best = [[INF] * (m + 1) for _ in range(n + 1)]
    cut = [[0] * (m + 1) for _ in range(n + 1)]
    best[0][0] = 0
    for c in range(1, n + 1):
        for j in range(1, m + 1):
            for k in range(j):
                v = max(best[c - 1][k], pre[j] - pre[k])
                if v < best[c][j]:
                    best[c][j], cut[c][j] = v, k
    cols, j = [], m
    for c in range(n, 0, -1):
        k = cut[c][j]
        cols.insert(0, list(range(k, j)))
        j = k
    size = lambda c: sum(hs[i] + gap for i in c)
    score = lambda cs: sum(size(c) ** 4 for c in cs)
    improved = True
    while improved:                   # local search: moves and swaps
        improved = False
        cur = score(cols)
        cand = None
        for a in range(n):
            for b in range(n):
                if a == b:
                    continue
                for x in cols[a]:
                    for y in [None] + (cols[b] if a < b else []):
                        na = [i for i in cols[a] if i != x] + ([y] if y is not None else [])
                        nb = [i for i in cols[b] if i != y] + [x]
                        if not na:
                            continue
                        new = cols[:]
                        new[a], new[b] = na, nb
                        s = score(new)
                        if s < cur * (1 - 1e-6):
                            cur, cand = s, new
        if cand:
            cols, improved = cand, True
    return sorted(sorted(c) for c in cols)   # first panel stays top left


def section_layout(sec, w, em, th):
    cw = (w - COL_GAP * (sec.cols - 1)) / sec.cols
    pl = [panel_layout(p, cw, em, th) for p in sec.panels]
    cols = balance([p[0] for p in pl], sec.cols, PANEL_GAP * em)
    tall = max(sum(pl[i][0] for i in c) + PANEL_GAP * em * (len(c) - 1) for c in cols)
    return cw, pl, cols, tall


def build(poster: Poster, releases, verbose=True):
    """Lay out a poster; returns (display list, body size in pt)."""
    import decor
    th = Theme(poster.meta["color"])
    top = decor.HEADER_H + 78
    foot = PAGE_H - 92
    inner = PAGE_W - 2 * MARGIN
    total = sum(s.cols for s in poster.sections)
    unit = (inner - COL_GAP * (total - 1)) / total
    SEC_HEAD = 250 if poster.sections[0].version else 0
    avail = foot - top - SEC_HEAD

    def attempt(em):
        """Tallest column at this body size, and the layout that gives it."""
        try:
            return measure(em)
        except CodeTooWide as e:
            if em <= MIN_BODY:
                raise
            too_wide.append(str(e))
            return float("inf"), None

    too_wide = []

    def measure(em):
        res = [section_layout(s, unit * s.cols + COL_GAP * (s.cols - 1), em, th)
               for s in poster.sections]
        return max(r[3] for r in res), res

    lo, hi = MIN_BODY, MAX_BODY
    if attempt(lo)[0] > avail:
        raise LayoutError(f"{poster.slug}: too much content, even at {lo} pt")
    if attempt(hi)[0] <= avail:
        lo = hi
    else:
        while hi - lo > .04:
            m = (lo + hi) / 2
            lo, hi = (m, hi) if attempt(m)[0] <= avail else (lo, m)
    em = lo
    _, res = attempt(em)
    items = decor.page(poster, th, releases)
    x0, fills = MARGIN, []
    for s, (cw, pl, cols, _) in zip(poster.sections, res):
        if s.version:
            items += decor.section_head(s, x0, top, unit * s.cols + COL_GAP * (s.cols - 1), th)
        for c in cols:
            used = sum(pl[i][0] for i in c) + PANEL_GAP * em * (len(c) - 1)
            slack = avail - used
            fills.append(used / avail)
            # spread what is left between panels (weight 4) and blocks (weight 1)
            slots = 4 * (len(c) - 1) + sum(len(pl[i][4]) for i in c)
            s1 = min(slack / slots, em * .62)
            y = top + SEC_HEAD
            for i in c:
                _, _, th_h, head, parts = pl[i]
                items += shift(head, x0, y)
                y += th_h
                for gap, h, its in parts:
                    y += gap + s1
                    over = max((x + sum(r.w for r in ln) - cw for t in its if isinstance(t, Text)
                                for x, _, ln in t.lines), default=0)
                    if over > 1:
                        raise LayoutError(f"{poster.slug}: text in '{pl[i][1]}' sticks out by {over:.0f} pt")
                    items += shift(its, x0, y)
                    y += h
                y += PANEL_GAP * em + 4 * s1
            x0 += cw + COL_GAP
    if verbose:
        print(f"  {poster.slug}: body {em:.1f} pt, column fill "
              + " ".join(f"{f:.0%}" for f in fills)
              + (f"; size limited by {too_wide[-1]}" if too_wide and max(fills) < .96 else ""))
    return items, em
