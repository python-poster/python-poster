"""Diagrams placed with "@name" in content files.

Each function draws on a posterlib.Canvas (origin top left, y down, units pt;
g.em is the body size) and returns the height it used.
"""
from posterlib import GREY, INK, NUMBER, RESULT, STRING, mix

WHITE = "#ffffff"


def _chain(g, steps, y=0, h=3.2, gap=1.3):
    """A row of labelled boxes joined by arrows."""
    e, n = g.em, len(steps)
    bw = (g.w - gap * e * (n - 1)) / n
    for i, (a, b) in enumerate(steps):
        x = i * (bw + gap * e)
        g.box(x, y, bw, h * e, a, sub=b)
        if i:
            g.arrow((x - gap * e + 3, y + h * e / 2), (x - 3, y + h * e / 2))
    return y + h * e


def d_pipeline(g):
    e = g.em
    y = _chain(g, [("Source", "hello.py"), ("Tokens", "tokenize"), ("Syntax tree", "ast")])
    bw = (g.w - 2.6 * e) / 3
    g.arrow((g.w - bw / 2, y + 3), (g.w - bw / 2, y + 1.5 * e - 3))
    y += 1.5 * e
    for i, (a, b) in enumerate([("Run", "evaluation loop"), ("Cache", "__pycache__/*.pyc"),
                                ("Bytecode", "code object")]):
        x = i * (bw + 1.3 * e)
        hot = i == 0
        g.box(x, y, bw, 3.2 * e, a, fill=g.th.accent if hot else None, color=WHITE if hot else INK, sub=b)
        if i:
            g.arrow((x - 3, y + 1.6 * e), (x - 1.3 * e + 3, y + 1.6 * e))
    return y + 3.2 * e


def d_names(g):
    e, w = g.em, g.w
    for i, n in enumerate("ab"):
        g.box(0, i * 2.5 * e, 3 * e, 1.9 * e, n, font="n", fill=mix(g.th.accent, WHITE, .75))
        g.arrow((3 * e + 4, (i * 2.5 + .95) * e), (w * .42 - 4, (1.5 + i * 1.4) * e))
    g.box(w * .42, 0, w * .58, 5 * e, "[1, 2, 3]", font="n", size=1.15,
          sub="one list object\nid  ·  type list  ·  value")
    g.text(0, 6 * e, "names", .9, color=GREY)
    g.text(w * .42, 6 * e, "object", .9, color=GREY)
    return 6.3 * e


def d_forelse(g):
    e, w = g.em, g.w
    b = w * .27
    g.box(0, 1.6 * e, b, 2.4 * e, "next item?")
    g.box(w * .42, 0, b, 2.4 * e, "loop body")
    g.box(w * .42, 3.6 * e, b, 2.4 * e, "else block", fill=g.th.accent, color=WHITE)
    g.box(w - b * .8, 1.6 * e, b * .8, 2.4 * e, "after loop")
    g.arrow((b + 3, 2.4 * e), (w * .42 - 3, 1.5 * e))
    g.text(b + .4 * e, 1.45 * e, "yes", .85, color=GREY)
    g.arrow((b + 3, 3.3 * e), (w * .42 - 3, 4.6 * e))
    g.text(b + .4 * e, 4.9 * e, "no more", .85, color=GREY)
    g.arrow((w * .69 + 3, 1.2 * e), (w - b * .8 - 3, 2.3 * e))
    g.text(w * .72, 1.1 * e, "break", .95, "n", STRING)
    g.arrow((w * .69 + 3, 4.8 * e), (w - b * .8 - 3, 3.4 * e))
    return 6.1 * e


def d_tower(g):
    e, w = g.em, g.w
    names = [("complex", "a + bj"), ("float", "64-bit"), ("int", "unbounded"), ("bool", "0 or 1")]
    for i, (n, s) in enumerate(names):
        x = i * w * .145
        bw = w - 2 * x if i < 3 else w - 2 * x
        y = i * 1.75 * e
        g.box(x, y, bw, (4 - i) * 1.75 * e - i * .0 * e, fill=mix(g.th.accent, WHITE, .88 - i * .15))
        g.text(w / 2, y + 1.25 * e, f"{n}  ", 1.05, "n", INK, "end")
        g.text(w / 2, y + 1.25 * e, s, .95, "r", INK)
    g.text(w / 2, 8 * e, "each inner type converts to the one around it", .9, color=GREY, anchor="middle")
    return 8.3 * e


def d_float(g):
    e, w = g.em, g.w
    parts = [("sign", "1 bit", .12, STRING), ("exponent", "11 bits", .27, NUMBER),
             ("fraction", "52 bits (+1 implied)", .61, RESULT)]
    x = 0
    for n, s, f, c in parts:
        g.box(x, 0, w * f - 5, 2.8 * e, n, fill=mix(c, WHITE, .82), sub=s)
        x += w * f
    g.text(w / 2, 4 * e, "value = (-1)^sign × 1.fraction × 2^(exponent - 1023)", .86, "m", anchor="middle")
    return 4.3 * e


def _segments(g, parts, y, h):
    """Adjacent boxes whose widths follow their label lengths."""
    tot = sum(p[2] for p in parts)
    x = 0
    for n, s, f, c in parts:
        w = g.w * f / tot
        g.box(x, y, w - 4, h * g.em, n, font="n", fill=mix(c, WHITE, .82), sub=s)
        x += w


def d_formatspec(g):
    a, e = g.th.accent, g.em
    _segments(g, [("*", "fill", 1, GREY), ("^", "align", 1.1, GREY), ("+", "sign", 1, a), ("#", "alt", 1, a),
                  ("0", "zero", 1, a), ("12", "width", 1.2, STRING), (",", "group", 1.2, NUMBER),
                  (".2", "precision", 1.8, NUMBER), ("f", "type", 1, RESULT)], 0, 3)
    g.text(0, 4.1 * e, "Every part is optional, but the order is fixed.", .9, color=GREY)
    return 4.5 * e


def d_utf8(g):
    e = g.em
    rows = [("A", ["41"], "U+0041"), ("é", ["C3", "A9"], "U+00E9"), ("€", ["E2", "82", "AC"], "U+20AC"),
            ("U+1F40D", ["F0", "9F", "90", "8D"], "snake emoji")]
    for i, (ch, bs, name) in enumerate(rows):
        y = i * 1.85 * e
        g.text(0, y + 1.1 * e, ch, 1.05, "n")
        for j, b in enumerate(bs):
            g.box(g.w * .22 + j * 3.2 * e, y, 3 * e, 1.55 * e, b, font="m",
                  fill=mix(g.th.accent, WHITE, .72 if j == 0 else .88))
        g.text(g.w, y + 1.1 * e, f"{name}, {len(bs)} byte{'s' * (len(bs) > 1)}", .9, color=GREY, anchor="end")
    return 7.3 * e


def d_slices(g):
    e = g.em
    c = g.w / 7
    x0 = c * .5
    for i, ch in enumerate("python"):
        x = x0 + i * c
        g.box(x + 2, 1.5 * e, c - 4, 2.1 * e, ch, font="n", size=1.3,
              fill=mix(g.th.accent, WHITE, .62) if 1 <= i < 4 else None)
        g.text(x, 1.1 * e, str(i), .95, "m", anchor="middle")
        g.text(x, 4.6 * e, str(i - 6), .95, "m", STRING, anchor="middle")
    g.text(x0 + 6 * c, 1.1 * e, "6", .95, "m", anchor="middle")
    g.line((x0 + c, 5.2 * e), (x0 + c, 5.6 * e), (x0 + 4 * c, 5.6 * e), (x0 + 4 * c, 5.2 * e))
    g.text(x0 + 2.5 * c, 6.7 * e, 's[1:4] is s[-5:-2]: indexes point between items', .95, anchor="middle")
    return 7 * e


def d_sets(g):
    """Four operators as bars over the shared axis: only a, both, only b."""
    e, w = g.em, g.w
    cw = w / 4
    for i, (op, on) in enumerate([("a | b", (1, 1, 1)), ("a & b", (0, 1, 0)), ("a - b", (1, 0, 0)),
                                  ("a ^ b", (1, 0, 1))]):
        x = i * cw
        for j, o in enumerate(on):
            g.box(x + j * cw * .29 + 4, 0, cw * .29 - 4, 2 * e, ["a", "both", "b"][j], size=.85,
                  fill=g.th.accent if o else None, color=WHITE if o else GREY)
        g.text(x + cw * .435, 3.1 * e, op, 1, "n", anchor="middle")
    return 3.4 * e


def d_params(g):
    a, e = g.th.accent, g.em
    _segments(g, [("a, b", "positional\nonly", 1.6, STRING), ("/", "", .5, GREY), ("c", "either\nway", 1.1, a),
                  ("*args", "extra\npositional", 1.5, NUMBER), ("d, e=5", "keyword\nonly", 1.5, RESULT),
                  ("**kw", "extra\nkeyword", 1.3, NUMBER)], 0, 4.3)
    return 4.3 * e


def d_legb(g):
    e, w = g.em, g.w
    rows = [("Built-in", "len, print, ValueError"), ("Global", "names at module level"),
            ("Enclosing", "outer functions, inner to outer"), ("Local", "this function")]
    for i, (n, s) in enumerate(rows):
        g.box(i * 1.3 * e, i * 1.75 * e, w - 2.6 * i * e, (4 - i) * 1.75 * e + (3 - i) * .45 * e,
              fill=mix(g.th.accent, WHITE, .9 - i * .14))
        g.text((i * 1.3 + .6) * e, (i * 1.75 + 1.2) * e, n, 1.05, "c")
        g.text((i * 1.3 + 6) * e, (i * 1.75 + 1.2) * e, s, .92)
    h = 4 * 1.75 * e + 3 * .45 * e
    g.text(0, h + 1.2 * e, "Search starts at Local and moves outward; then NameError.", .9, color=GREY)
    return h + 1.5 * e


def d_decorator(g):
    return _chain(g, [("add(2, 3)", "caller"), ("wrapper", "before"), ("original add", "runs"),
                      ("wrapper", "after"), ("5", "result")], h=3, gap=1.1)


def d_attrs(g):
    e = g.em
    y = _chain(g, [("a.limit", "lookup"), ("instance", "a.__dict__"), ("class", "Bag.__dict__"),
                   ("bases", "along the MRO"), ("AttributeError", "not found")], h=3, gap=1.1)
    g.text(0, y + 1.2 * e, "Reading searches left to right. Assigning always writes to the instance.", .9, color=GREY)
    return y + 1.5 * e


def d_mro(g):
    e, w = g.em, g.w
    bw, bh = w * .16, 1.9 * e
    P = {"object": (.22, 0), "A": (.22, 3), "B": (.04, 6), "C": (.40, 6), "D": (.22, 9)}
    cen = lambda n: (P[n][0] * w + bw / 2, P[n][1] * e)
    for c, p in [("A", "object"), ("B", "A"), ("C", "A"), ("D", "B"), ("D", "C")]:
        (x0, y0), (x1, y1) = cen(c), cen(p)
        g.arrow((x0, y0 - 2), (x1, y1 + bh + 3))
    for n, (x, y) in P.items():
        g.box(x * w, y * e, bw, bh, n, font="n", fill=mix(g.th.accent, WHITE, .78))
    g.text(w * .66, 1.2 * e, "Search order for D", 1, "c")
    for i, n in enumerate(["D", "B", "C", "A", "object"]):
        g.box(w * .66, (2 + i * 1.8) * e, w * .34, 1.55 * e, f"{i + 1}  {n}", font="n",
              fill=g.th.accent if i == 0 else None, color=WHITE if i == 0 else INK)
    return 11 * e


def d_lifecycle(g):
    return _chain(g, [("C(x)", "call the class"), ("__new__", "allocate"), ("__init__", "set up"),
                      ("in use", "refs > 0"), ("__del__", "refs = 0")], h=3, gap=1.1)


def d_binop(g):
    e = g.em
    y = _chain(g, [("a.__add__(b)", "try first"), ("b.__radd__(a)", "if NotImplemented"),
                   ("TypeError", "if both decline")], h=3, gap=3.2)
    return y


def d_attrlookup(g):
    e, w = g.em, g.w
    steps = [("data descriptor", "on the type, with __set__"), ("instance dict", "obj.__dict__"),
             ("class attribute", "or non-data descriptor, along the MRO"), ("__getattr__", "if defined"),
             ("AttributeError", "")]
    g.text(0, 1 * e, "obj.name is looked up in this order:", .95)
    for i, (a, b) in enumerate(steps):
        y = (1.6 + i * 1.9) * e
        g.box(0, y, 1.7 * e, 1.6 * e, str(i + 1), font="h", fill=g.th.accent, color=WHITE)
        g.box(1.9 * e, y, w - 1.9 * e, 1.6 * e)
        g.text(2.5 * e, y + 1.15 * e, a, 1, "c")
        g.text(w * .40, y + 1.15 * e, b, .92)
    return 11 * e


def d_metaclass(g):
    e, w = g.em, g.w
    xs = [(0, "w", "instance"), (.36, "Widget", "class"), (.72, "Meta", "metaclass")]
    for i, (x, a, b) in enumerate(xs):
        g.box(x * w, 0, w * .28, 3 * e, a, font="n", sub=b,
              fill=mix(g.th.accent, WHITE, .9 - .14 * i))
        if i:
            g.arrow((x * w - w * .08 + 3, 1.5 * e), (x * w - 3, 1.5 * e))
    g.text(0, 4.1 * e, "Arrows mean type(x): each object is made by the one to its right.", .9, color=GREY)
    return 4.4 * e


def d_iterproto(g):
    return _chain(g, [("iterable", "list, str, dict, file"), ("iterator", "iter(x)"), ("item", "next(it)"),
                      ("StopIteration", "when empty")], h=3)


def d_genstates(g):
    e, w = g.em, g.w
    b = w * .2
    xs = [0, .267 * w, .533 * w, .8 * w]
    for x, (n, s) in zip(xs, [("created", "not started"), ("running", "executing"), ("suspended", "at a yield"),
                              ("closed", "finished")]):
        g.box(x, 1.5 * e, b, 3 * e, n, sub=s)
    g.arrow((b + 3, 3 * e), (xs[1] - 3, 3 * e))
    g.arrow((xs[1] + b + 3, 2.4 * e), (xs[2] - 3, 2.4 * e))
    g.arrow((xs[2] - 3, 3.7 * e), (xs[1] + b + 3, 3.7 * e))
    g.arrow((xs[2] + b + 3, 3 * e), (xs[3] - 3, 3 * e))
    g.text((xs[1] + b + xs[2]) / 2, 1.1 * e, "yield", .9, "m", anchor="middle")
    g.text((xs[1] + b + xs[2]) / 2, 5.5 * e, "next, send", .9, "m", anchor="middle")
    g.arrow((xs[1] + b * .3, 4.5 * e + 3), (xs[1] + b * .3, 6.3 * e), (xs[3] + b / 2, 6.3 * e),
            (xs[3] + b / 2, 4.5 * e + 3))
    g.text(xs[3] - .3 * e, 7.3 * e, "return, or an exception", .9, color=GREY, anchor="end")
    return 7.6 * e


def d_pipegen(g):
    return _chain(g, [("source", "lines"), ("read", "strip"), ("keep", "filter"), ("field", "extract"),
                      ("list()", "pulls items")], h=3, gap=1.1)


def d_with(g):
    return _chain(g, [("expression", "make manager"), ("__enter__", "setup"), ("block", "your code"),
                      ("__exit__", "always runs")], h=3)


def d_tryflow(g):
    e, w = g.em, g.w
    b, h = w * .22, 2.8 * e
    mid, up, low = 1.8 * e, 0, 3.6 * e
    g.box(0, mid, b, h, "try")
    g.box(w * .39, up, b, h, "else", sub="no exception")
    g.box(w * .39, low, b, h, "except", sub="type matches")
    g.box(w - b, mid, b, h, "finally", fill=g.th.accent, color=WHITE, sub="always")
    for y, t, ty, k in ((up, "ok", 1.6, -.5), (low, "raised", 5.8, .5)):
        g.arrow((b + 3, mid + h / 2 + k * e), (w * .39 - 3, y + h / 2))
        g.text(b + w * .05, ty * e, t, .9, color=GREY)
        g.arrow((w * .39 + b + 3, y + h / 2), (w - b - 3, mid + h / 2 + k * e))
    g.text(w / 2, 7.5 * e, "No matching except: finally runs, then the exception continues up.", .9, color=GREY,
           anchor="middle")
    return 7.8 * e


def d_variance(g):
    e, w = g.em, g.w
    rows = [("covariant", "Box[Dog] fits Box[Animal]", "T is only produced", "Sequence, Iterator"),
            ("contravariant", "Box[Animal] fits Box[Dog]", "T is only consumed", "Callable arguments"),
            ("invariant", "neither fits the other", "both", "list, dict values")]
    for i, (n, a, b, c) in enumerate(rows):
        x = i * w / 3
        g.box(x, 0, w / 3 - 8, 5.6 * e, fill=mix(g.th.accent, WHITE, .86))
        m = x + w / 6 - 4
        fit = lambda s, z, f: min(z, (w / 3 - 24) / (g.em * _adv(s, f)))
        g.text(m, 1.3 * e, n, 1.05, "c", anchor="middle")
        g.text(m, 2.6 * e, a, fit(a, .88, "r"), "b", anchor="middle")
        g.text(m, 3.8 * e, b, .88, anchor="middle")
        g.text(m, 5 * e, c, fit(c, .86, "m"), "m", color=GREY, anchor="middle")
    return 5.6 * e


def _adv(s, f):
    from posterlib import advance
    return advance(s, "b" if f == "r" else f)


def d_narrow(g):
    e, w = g.em, g.w
    b = w * .27
    g.box(0, 0, b, 2 * e, "int | str | None", font="n")
    g.box(w * .42, 0, b, 2 * e, "int | str", font="n")
    g.box(w - b * .7, 0, b * .7, 2 * e, "int", font="n", fill=g.th.accent, color=WHITE)
    g.arrow((b + 3, e), (w * .42 - 3, e))
    g.arrow((w * .42 + b + 3, e), (w - b * .7 - 3, e))
    g.text(0, 3.2 * e, "x is None: return", .9, "m", GREY)
    g.text(w * .42, 3.2 * e, "isinstance(x, str): return", .9, "m", GREY)
    return 3.5 * e


def d_concurrency(g):
    e, w = g.em, g.w
    def q(x, y, s, bw):
        g.box(x, y, bw, 2 * e, s)
    b = w * .27
    q(0, 2.5 * e, "Mostly waiting?", b)
    q(w * .365, .9 * e, "Library is async?", b)
    q(w * .365, 4.4 * e, "Need shared memory?", b)
    out = [("asyncio", 0), ("threads", 1.65), ("free-threaded", 3.8), ("processes", 5.45)]
    for n, y in out:
        g.box(w * .75, y * e, w * .25, 1.45 * e, n, font="n", size=.95, fill=g.th.accent, color=WHITE)
    g.arrow((b + 3, 2.9 * e), (w * .365 - 3, 1.9 * e))
    g.arrow((b + 3, 3.7 * e), (w * .365 - 3, 5.4 * e))
    g.text(b + .5 * e, 1.8 * e, "yes", .85, color=GREY)
    g.text(b + .5 * e, 5.3 * e, "no", .85, color=GREY)
    for y0, y1, t, ty in [(1.5, .75, "yes", .6), (2.2, 2.3, "no", 3.1), (5, 4.5, "yes", 4.4), (5.8, 6.15, "no", 6.8)]:
        g.arrow((w * .365 + b + 3, y0 * e), (w * .75 - 3, y1 * e))
        g.text(w * .69, ty * e, t, .85, color=GREY, anchor="middle")
    return 7.1 * e


def _lanes(g, rows, y=0):
    """Timeline rows: (label, [(start, end, kind)]) with kind run/wait."""
    e, w = g.em, g.w
    x0 = 6.2 * e
    span = w - x0
    for i, (n, bars) in enumerate(rows):
        yy = y + i * 1.6 * e
        g.text(0, yy + 1 * e, n, .92, "c")
        g.line((x0, yy + .65 * e), (w, yy + .65 * e), color=mix(GREY, WHITE, .6), sw=1.4)
        for a, b, k in bars:
            if k == "run":
                g.box(x0 + a * span, yy + .1 * e, (b - a) * span, 1.1 * e, r=.1, fill=g.th.accent)
            else:
                g.box(x0 + a * span, yy + .35 * e, (b - a) * span, .6 * e, r=.1, fill=g.th.mid)
    return y + len(rows) * 1.6 * e


def _legend(g, y, run, wait=None):
    e = g.em
    g.box(0, y + .2 * e, 1.2 * e, .8 * e, r=.1, fill=g.th.accent)
    g.text(1.6 * e, y + .95 * e, run, .88, color=GREY)
    if wait:
        g.box(g.w * .45, y + .3 * e, 1.2 * e, .6 * e, r=.1, fill=g.th.mid)
        g.text(g.w * .45 + 1.6 * e, y + .95 * e, wait, .88, color=GREY)
    return y + 1.4 * e


def d_eventloop(g):
    y = _lanes(g, [("main", [(0, .08, "run"), (.08, .88, "wait"), (.88, 1, "run")]),
                   ("task a", [(.1, .2, "run"), (.2, .76, "wait"), (.76, .86, "run")]),
                   ("task b", [(.22, .32, "run"), (.32, .52, "wait"), (.52, .62, "run")])])
    return _legend(g, y, "running: only one at a time", "awaiting")


def d_gil(g):
    e = g.em
    g.text(0, 1 * e, "With the GIL", 1, "c")
    y = _lanes(g, [("thread 1", [(0, .24, "run"), (.5, .74, "run")]),
                   ("thread 2", [(.25, .49, "run"), (.75, .99, "run")])], 1.4 * e)
    g.text(0, y + 1.3 * e, "Free-threaded", 1, "c")
    y = _lanes(g, [("thread 1", [(0, .49, "run")]), ("thread 2", [(0, .49, "run")])], y + 1.7 * e)
    return _legend(g, y, "running Python code")


def d_import(g):
    e = g.em
    y = _chain(g, [("sys.modules", "already loaded?"), ("finders", "sys.meta_path"), ("spec", "where, how")], gap=1.5)
    bw = (g.w - 3 * e) / 3
    g.arrow((g.w - bw / 2, y + 3), (g.w - bw / 2, y + 1.4 * e - 3))
    y += 1.4 * e
    for i, (a, b) in enumerate([("bind name", "in your module"), ("execute", "run its code once"),
                                ("loader", "create module")]):
        x = i * (bw + 1.5 * e)
        g.box(x, y, bw, 3.2 * e, a, sub=b, fill=g.th.accent if i == 0 else None, color=WHITE if i == 0 else INK)
        if i:
            g.arrow((x - 3, y + 1.6 * e), (x - 1.5 * e + 3, y + 1.6 * e))
    g.arrow((bw / 2, y - 1.4 * e + 3), (bw / 2, y - 3))
    g.text(bw / 2 + .5 * e, y - .4 * e, "yes", .85, color=GREY)
    return y + 3.2 * e


def d_path(g):
    e, w = g.em, g.w
    parts = ["/", "home", "/", "ada", "/", "notes", ".tar", ".gz"]
    s = "".join(parts)
    size = min(1.5, w / (len(s) * .6 * e))
    cw = .6 * size * e
    x0 = (w - cw * len(s)) / 2
    g.text(x0, 1.5 * e, s, size, "m")
    def br(a, b, y, label):
        g.line((x0 + a * cw + 3, y - .35 * e), (x0 + a * cw + 3, y), (x0 + b * cw - 3, y), (x0 + b * cw - 3, y - .35 * e))
        g.text(x0 + (a + b) / 2 * cw, y + 1.05 * e, label, .92, "m", anchor="middle")
    n = len(s)
    br(0, 9, 2.4 * e, ".parent")
    br(10, n, 2.4 * e, ".name")
    br(10, n - 3, 4.4 * e, ".stem")
    br(n - 3, n, 4.4 * e, ".suffix")
    return 5.9 * e


def d_tiers(g):
    e = g.em
    y = _chain(g, [("source", "text"), ("tokens", "tokenizer"), ("AST", "parser"), ("bytecode", "compiler")], h=3)
    g.text(0, y + 1.5 * e, "then, as the code gets hotter", .9, color=GREY)
    y += 2 * e
    w = g.w / 3
    for i, (a, b) in enumerate([("Tier 1", "plain bytecode"), ("Tier 1, specialised", "type-specific bytecode"),
                                ("Tier 2", "optimised trace, JIT code")]):
        hot = i == 2
        h = (2.6 + i * .5) * e
        g.box(i * w, y + 3.6 * e - h, w - 5, h, a, sub=b,
              fill=mix(g.th.accent, WHITE, .85 - i * .18) if not hot else g.th.accent, color=WHITE if hot else INK)
    return y + 3.6 * e


def d_stack(g):
    e, w = g.em, g.w
    cols = [("LOAD x", ["x"]), ("LOAD 2", ["2", "x"]), ("MULTIPLY", ["x*2"]), ("LOAD 1", ["1", "x*2"]),
            ("ADD", ["x*2+1"]), ("RETURN", [])]
    c = w / 6
    for i, (n, st) in enumerate(cols):
        g.text(i * c + c / 2, 4.5 * e, n, .8, "n", anchor="middle")
        for j, v in enumerate(reversed(st)):
            g.box(i * c + 6, (1.8 - j * 1.6) * e, c - 12, 1.45 * e, v, font="m", size=.95,
                  fill=mix(g.th.accent, WHITE, .75))
        g.line((i * c + 6, 3.35 * e), ((i + 1) * c - 6, 3.35 * e), sw=3)
    g.text(0, 5.8 * e, "The value stack after each instruction of x * 2 + 1.", .9, color=GREY)
    return 6.1 * e


def d_pyobject(g):
    e, w = g.em, g.w
    b = w * .31
    for i, (t, rows) in enumerate([("int", ["ob_refcnt", "ob_type", "size and sign", "digits, 30 bits each"]),
                                   ("list", ["ob_refcnt", "ob_type", "length", "pointer to items", "capacity"]),
                                   ("str", ["ob_refcnt", "ob_type", "length", "hash, cached", "state: 1, 2, 4 bytes",
                                            "characters"])]):
        x = i * (w - b) / 2
        g.text(x, 1 * e, t, 1.05, "n")
        for j, r in enumerate(rows):
            g.box(x, (1.5 + j * 1.5) * e, b, 1.4 * e, r, font="m" if j < 2 else "r", size=.9, r=.1,
                  fill=mix(g.th.accent, WHITE, .7) if j < 2 else None)
    g.text(0, 10 * e + 1.2 * e, "Every object starts with the same two fields, the PyObject header.", .9, color=GREY)
    return 11.5 * e


def d_gc(g):
    e, w = g.em, g.w
    b = w * .13
    g.box(0, .9 * e, b * 1.2, 1.9 * e, "names", fill=mix(g.th.accent, WHITE, .7))
    g.box(w * .24, .9 * e, b, 1.9 * e, "A")
    g.arrow((b * 1.2 + 3, 1.85 * e), (w * .24 - 3, 1.85 * e))
    g.text(0, 4 * e, "reachable: kept", .9, color=GREY)
    for x, n in ((.56, "B"), (.84, "C")):
        g.box(x * w, .9 * e, b, 1.9 * e, n, fill=WHITE, stroke=STRING)
    g.arrow((.56 * w + b + 3, 1.4 * e), (.84 * w - 3, 1.4 * e), color=STRING)
    g.arrow((.84 * w - 3, 2.3 * e), (.56 * w + b + 3, 2.3 * e), color=STRING)
    g.text(.56 * w, 4 * e, "only each other: collected", .9, color=GREY)
    return 4.4 * e
