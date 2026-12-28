#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""The Packs page's frames: web/packs/img/frames/*.webp and *.svg, one a pack, each a CSS border-image.

  python3 tools/make_frames.py PATH/TO/fm1-sesh/web/img

Three are the painted borders of SESH's rooms, cut from the rooms' own pictures: the pub's for Saints & Sinners (its
bottom strip, turned round all four sides, a roundel at each corner), the tea house's for Bosphorus, the pavilion's for
Engawa. The rooftop's picture has no border, so Mela's is drawn from the phulkari diamond on that room's signs; Still
Air's and Wind Chimes' have no room and are drawn here. Needs Pillow. Run again only if a room's picture changes."""
import sys
from pathlib import Path
from PIL import Image
OUT = Path(__file__).resolve().parent.parent / "web" / "packs" / "img" / "frames"


def ring(src, box, c, name):
    """A picture's own border: the box around it, c deep, its inside left clear."""
    im = Image.open(src).convert("RGBA").crop(box)
    im.paste((0, 0, 0, 0), (c, c, im.width - c, im.height - c))
    im.save(OUT / name, quality=88, method=6)


def pub(src, y0, y1, corner, x0, x1, name):
    """The pub's bottom strip from roundel to roundel: the strip on each side, the roundel at each corner."""
    im = Image.open(src).convert("RGBA")
    c = y1 - y0
    strip, knob = im.crop((x0, y0, x1, y1)), im.crop((corner - c // 2, y0, corner - c // 2 + c, y1))
    n = strip.width
    out = Image.new("RGBA", (n + 2 * c, n + 2 * c))
    out.paste(strip, (c, n + c)); out.paste(strip.rotate(180), (c, 0))
    out.paste(strip.rotate(90, expand=True), (n + c, c)); out.paste(strip.rotate(-90, expand=True), (0, c))
    for x in (0, n + c):
        for y in (0, n + c):
            out.paste(knob, (x, y))
    out.save(OUT / name, quality=88, method=6)


def drawn(name, c, n, edge, corner, ground):
    """An SVG frame, c deep: `edge` is n long and c deep, drawn for the top, and is turned for the other three."""
    t = n + 2 * c
    turns = "".join(f'<g transform="rotate({a} {t / 2} {t / 2})"><g transform="translate({c} 0)">{edge}</g>{corner}</g>' for a in (0, 90, 180, 270))
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{t}" height="{t}" viewBox="0 0 {t} {t}">'
                            f'<path fill="{ground}" fill-rule="evenodd" d="M0 0h{t}v{t}H0zM{c} {c}v{n}h{n}V{c}z"/>{turns}</svg>\n', encoding="utf-8")


def main():
    rooms = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    pub(rooms / "pub.jpg", 657, 703, 368, 391, 631, "saints-sinners.webp")
    ring(rooms / "tr" / "room.jpg", (21, 21, 1323, 735), 85, "bosphorus.webp")
    ring(rooms / "jp" / "room.jpg", (25, 21, 1319, 735), 44, "engawa.webp")
    # Mela: the shawl's diamonds, magenta and marigold, a small one between each pair
    dia = lambda x, y, r, f: f'<path fill="{f}" d="M{x} {y - r}l{r} {r}l{-r} {r}l{-r} {-r}z"/>'
    gem = lambda x: dia(x, 16, 14, "#f6d9a0") + dia(x, 16, 12, "#b8306a") + dia(x, 16, 7.5, "#e8a028") + dia(x, 16, 3.5, "#b8306a")
    lines = '<path fill="#e8a028" d="M0 0h96v1.6H0zM0 30.4h96V32H0z"/>'
    small = "".join(dia(x, y, 3, "#e8762c") for x in (0, 32, 64, 96) for y in (7, 25))
    drawn("mela.svg", 32, 96, lines + small + "".join(gem(x) for x in (16, 48, 80)), gem(16), "#7d1548")
    # Still Air: rings spreading on still water, and a slow swell under them
    rings = "".join(f'<circle cx="{x}" cy="14" r="{r}" fill="none" stroke="#efeaf8" stroke-width="1" opacity="{o}"/>'
                    for x in (30, 90) for r, o in ((2, 1), (5.5, .8), (9, .5), (12.5, .28)))
    swell = "".join(f'<path d="M0 {y}q15 -5 30 0t30 0t30 0t30 0" fill="none" stroke="#b9a9e0" stroke-width="1" opacity=".55"/>' for y in (5, 23))
    drawn("still-air.svg", 28, 120, swell + rings, '<circle cx="14" cy="14" r="4" fill="#efeaf8"/><circle cx="14" cy="14" r="8.5" fill="none" stroke="#efeaf8" opacity=".6"/>', "#65528f")
    # Wind Chimes: copper tubes end to end on a cord, a ring at each corner
    tube = lambda x, w: (f'<rect x="{x}" y="7" width="{w}" height="14" rx="3" fill="#b5673a"/><path fill="#eab389" d="M{x + 3} 9.5h{w - 6}v2.6h{6 - w}z"/>'
                         f'<path fill="#87451f" d="M{x + 3} 17h{w - 6}v2h{6 - w}z"/><circle cx="{x + 6}" cy="14" r="1.8" fill="#173f35"/><circle cx="{x + w - 6}" cy="14" r="1.8" fill="#173f35"/>')
    drawn("wind-chimes.svg", 28, 160, '<path stroke="#e8dcc0" stroke-width="1.6" d="M0 14h160"/>' + tube(8, 62) + tube(82, 40) + tube(134, 20),
          '<circle cx="14" cy="14" r="7" fill="none" stroke="#e0a071" stroke-width="3"/>', "#1f5a4b")
    # Addis: the yellow daisies of the September new year (Adey Abeba's), a bud between each pair, on deep teal
    petal = lambda x, y, r, w, n: "".join(f'<ellipse cx="{x}" cy="{y - r}" rx="{w}" ry="{r * .62:.1f}" fill="#f2b632" transform="rotate({360 / n * i:g} {x} {y})"/>' for i in range(n))
    daisy = lambda x: petal(x, 15, 7, 2.7, 8) + f'<circle cx="{x}" cy="15" r="3.6" fill="#8a4a1c"/>'
    bud = lambda x: f'<circle cx="{x}" cy="15" r="3.2" fill="#c8502f"/><circle cx="{x}" cy="15" r="1.2" fill="#f6e7c8"/>'
    drawn("addis.svg", 30, 120, '<path fill="#f6e7c8" d="M0 0h120v1.4H0zM0 28.6h120V30H0z"/>' + "".join(daisy(x) for x in (20, 60, 100)) + "".join(bud(x) for x in (0, 40, 80, 120)), daisy(15), "#134e52")
    for f in sorted(OUT.iterdir()):
        print(f"{f.name} {f.stat().st_size} B")


main()
