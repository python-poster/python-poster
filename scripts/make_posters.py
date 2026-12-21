#!/usr/bin/env python3
"""Generate the posters.

    python scripts/make_posters.py                 # everything, 150 dpi PNGs
    python scripts/make_posters.py 04 history      # only files whose name matches
    python scripts/make_posters.py --dpi 300       # print-resolution PNGs
    python scripts/make_posters.py --no-png        # quick layout check

Every run also writes output/python-posters-all.pdf: all posters, one per
page, in content-file order, with bookmarks. It is assembled from the
per-poster PDFs, so a partial rebuild still refreshes it.
"""
import argparse
import datetime as dt
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posterlib as pl

# final release dates of every 3.x feature release
DATES = {"3.0": "2008-12-03", "3.1": "2009-06-27", "3.2": "2011-02-20", "3.3": "2012-09-29",
         "3.4": "2014-03-16", "3.5": "2015-09-13", "3.6": "2016-12-23", "3.7": "2018-06-27",
         "3.8": "2019-10-14", "3.9": "2020-10-05", "3.10": "2021-10-04", "3.11": "2022-10-24",
         "3.12": "2023-10-02", "3.13": "2024-10-07", "3.14": "2025-10-07", "3.15": "2026-10-09"}
RELEASES = [(v, f"{dt.date.fromisoformat(d):%b %Y}", dt.date.fromisoformat(d).toordinal())
            for v, d in DATES.items()]


def render(path, out, dpi, png):
    poster = pl.parse(path)
    title = f"{poster.meta['title']} | Python 3.15 posters"
    items, em = pl.build(poster, RELEASES)
    for kind in ("svg", "pdf", "png"):
        (out / kind).mkdir(parents=True, exist_ok=True)
    (out / "svg" / f"{path.stem}.svg").write_text(
        pl.to_svg(items, title, poster.meta["sub"]), encoding="utf-8")
    pdf = out / "pdf" / f"{path.stem}.pdf"
    pl.to_pdf(items, pdf, title, poster.meta["sub"])
    if png:
        pl.to_png(pdf, out / "png" / f"{path.stem}.png", dpi)
    return path.stem


COMBINED = "python-posters-all.pdf"


def combine(out):
    """Merge the per-poster PDFs into one file, in content order, with bookmarks."""
    import pymupdf
    posters = [pl.parse(f) for f in sorted((pl.ROOT / "content").glob("*.md"))]
    missing = [p.slug for p in posters if not (out / "pdf" / f"{p.slug}.pdf").exists()]
    if missing:
        print(f"{COMBINED} not written: missing {', '.join(missing)}", file=sys.stderr)
        return False
    doc, toc, group = pymupdf.open(), [], None
    for p in posters:
        with pymupdf.open(out / "pdf" / f"{p.slug}.pdf") as part:
            doc.insert_pdf(part)
        kind = "Version history" if p.sections[0].version else "Language reference"
        if kind != group:
            group = kind
            toc.append([1, kind, len(doc)])
        toc.append([2, f"{p.meta['title']}: {p.meta['sub']}", len(doc)])
    doc.set_toc(toc)
    doc.set_metadata({"title": "Python 3.15 posters", "creator": "python-poster",
                      "subject": f"{len(posters)} posters, 72 x 48 in",
                      "keywords": f"CC0 1.0 Universal, public domain, {pl.CC0_URL}"})
    # garbage=4 merges identical objects, so the fonts are stored once, not once per page
    doc.save(out / COMBINED, garbage=4, deflate=True, deflate_fonts=True)
    doc.close()
    print(f"{COMBINED}: {len(posters)} pages")
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("match", nargs="*", help="substrings of content file names (default: all)")
    ap.add_argument("--out", type=Path, default=pl.ROOT / "output")
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--no-png", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    files = [f for f in sorted((pl.ROOT / "content").glob("*.md"))
             if not a.match or any(m in f.stem for m in a.match)]
    if not files:
        ap.error("no content files match")
    failed = 0
    with ProcessPoolExecutor(a.jobs) as pool:
        jobs = {pool.submit(render, f, a.out, a.dpi, not a.no_png): f for f in files}
        for j in as_completed(jobs):
            if e := j.exception():
                failed += 1
                print(f"FAILED {jobs[j].name}: {type(e).__name__}: {e}", file=sys.stderr)
    print(f"{len(files) - failed} of {len(files)} posters written to {a.out}")
    combined = combine(a.out)
    return bool(failed) or not combined


if __name__ == "__main__":
    sys.exit(main())
