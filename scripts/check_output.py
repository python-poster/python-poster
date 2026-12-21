#!/usr/bin/env python3
"""Check generated files: size, editable text, fonts, and that SVG, PDF and PNG agree."""
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pymupdf

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "output")
SVG = "{http://www.w3.org/2000/svg}"


def squash(s):
    return "".join(s.split())


def check(stem):
    bad = []
    doc = pymupdf.open(OUT / "pdf" / f"{stem}.pdf")
    page = doc[0]
    if len(doc) != 1 or (page.rect.width, page.rect.height) != (5184, 3456):
        bad.append(f"PDF is {len(doc)} page(s) of {page.rect}")
    if page.get_images():
        bad.append("PDF contains raster images")
    for f in page.get_fonts():
        if "Plex" not in f[3] or "+" in f[3] or not doc.extract_font(f[0])[3]:
            bad.append(f"PDF font {f[3]} is foreign, subset or not embedded")
    pdf_text = page.get_text("text", clip=pymupdf.INFINITE_RECT())
    if "CC0 1.0 Universal" not in pdf_text or "CC0" not in (doc.metadata.get("keywords") or ""):
        bad.append("CC0 statement or PDF licence metadata is missing")
    for x0, y0, x1, y1, *_ in page.get_text("blocks", clip=pymupdf.INFINITE_RECT()):
        if x0 < 0 or y0 < -60 or x1 > 5184 or y1 > 3456:
            bad.append(f"text off the page at {x0:.0f},{y0:.0f}")
    root = ET.parse(OUT / "svg" / f"{stem}.svg").getroot()
    if "publicdomain/zero/1.0" not in ET.tostring(root, encoding="unicode"):
        bad.append("SVG licence metadata is missing")
    if (root.get("width"), root.get("height")) != ("72in", "48in"):
        bad.append("SVG size is wrong")
    if any(True for _ in root.iter(SVG + "image")):
        bad.append("SVG contains raster images")
    texts = ["".join(t.itertext()) for t in root.iter(SVG + "text")]
    a, b = sorted(squash("".join(texts))), sorted(squash(pdf_text))
    if a != b:
        bad.append(f"SVG and PDF text differ ({len(a)} and {len(b)} characters)")
    png = OUT / "png" / f"{stem}.png"
    size = "no PNG"
    if png.exists():
        head = png.read_bytes()[:24]
        w, h = int.from_bytes(head[16:20]), int.from_bytes(head[20:24])
        size = f"{w}x{h}"
        if w * 2 != h * 3:
            bad.append(f"PNG is {size}")
    return f"{stem}: {len(texts)} text objects, {len(a)} characters, PNG {size}", bad


def check_combined(stems):
    """The combined PDF must hold every poster, in order, page for page."""
    path = OUT / "python-posters-all.pdf"
    if not path.exists():
        return ["python-posters-all.pdf is missing"]
    bad = []
    with pymupdf.open(path) as doc:
        if len(doc) != len(stems):
            return [f"combined PDF has {len(doc)} pages, expected {len(stems)}"]
        for i, stem in enumerate(stems):
            with pymupdf.open(OUT / "pdf" / f"{stem}.pdf") as one:
                if squash(doc[i].get_text()) != squash(one[0].get_text()):
                    bad.append(f"combined PDF page {i + 1} is not {stem}")
        if len(doc.get_toc()) != len(stems) + 2:
            bad.append("combined PDF bookmarks are incomplete")
        fonts = {f[3] for page in doc for f in page.get_fonts()}
        if xrefs := {f[0] for page in doc for f in page.get_fonts()}:
            if len(xrefs) != len(fonts):
                bad.append(f"combined PDF stores {len(xrefs)} font copies for {len(fonts)} fonts")
    return bad


if __name__ == "__main__":
    stems = sorted(p.stem for p in (OUT / "pdf").glob("*.pdf"))
    failed = 0
    with ProcessPoolExecutor(8) as ex:
        for line, bad in ex.map(check, stems):
            print(("FAIL " if bad else "ok   ") + line)
            for b in bad:
                print("       " + b)
            failed += bool(bad)
    print(f"{len(stems) - failed} of {len(stems)} posters passed")
    combined = check_combined(stems)
    print(("FAIL " if combined else "ok   ") + "python-posters-all.pdf")
    for b in combined:
        print("       " + b)
    sys.exit(bool(failed) or bool(combined) or not stems)
