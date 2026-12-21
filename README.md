# Python posters

Twenty 6 ft x 4 ft (72 x 48 in, landscape) posters: fifteen on the Python 3.15
language and library, five on what changed from 3.0 to 3.15.

| Folder | Contents |
|---|---|
| `output/python-posters-all.pdf` | All twenty posters in one PDF, in order, with bookmarks |
| `output/pdf` | Vector PDF, live text, complete fonts embedded: use these for printing |
| `output/svg` | Live text (`<text>`), one object per paragraph or code block |
| `output/png` | 10800 x 7200 pixels (150 dpi at full size) |
| `content` | Poster text, one Markdown-like file each |
| `scripts` | Generator, diagrams and checks |
| `fonts` | IBM Plex Sans, Sans Condensed and Mono (SIL Open Font License) |

> [!CAUTION]
> All posters were generated with Claude AI and are being reviewed for accuracy
> by slow, inefficient, and soon to be obsolete meatbags. If you find a
> mistake, please [open an
> issue](https://github.com/python-poster/python-poster/issues) so it can be fixed.

## License

The posters (text, layout and diagrams) are dedicated to the public domain
under CC0 1.0 Universal; the statement is printed at the bottom of every
poster and recorded in the PDF and SVG metadata. The fonts in `fonts/` and
embedded in the files remain under the SIL Open Font License (`fonts/OFL.txt`).

## Build

    pip install -r requirements.txt
    python scripts/make_posters.py                # all posters
    python scripts/make_posters.py 04 history     # only matching names
    python scripts/make_posters.py --dpi 300      # larger PNGs
    python scripts/check_output.py                # size, text, fonts

`verify_examples.py` runs every code example and compares the results printed
on the posters. It needs Python 3.15:

    uv run --python 3.15 scripts/verify_examples.py

## Editing

To edit the SVG or PDF files directly, first run `scripts/install_fonts.sh`
(on Windows, install `fonts/*.ttf`). Text does not re-flow between objects, so
for anything beyond small corrections edit `content/*.md` and rebuild: the
layout engine balances the columns and picks the largest type that fits.

Content syntax:

    ## Panel title            ### Sub-heading         - bullet
    | term :: meaning         (table row; |= is a header row, |~ a prose term)
    ~ name name name          (list of names)
    @d_name                   (diagram from scripts/diagrams.py)
    # 3.7 | date | tagline | columns     (release section, history posters)

Code goes in ```` ```py ```` blocks; `# → value` and `# ! Error` are checked by
`verify_examples.py`, and ```` ```py nx ```` blocks are only compiled.

The pages have no bleed. If your printer needs one, ask them to add it or to
trim: the header band is the only element that reaches the edge.
