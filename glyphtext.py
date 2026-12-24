#!/usr/bin/env python3
"""glyphtext — pixel text labels for Minecraft Bedrock glyph sheets. Requires Pillow."""
import argparse

from PIL import Image

from glyphlib import sheet
from glyphlib.font import DEFAULT_FONT, load_font
from glyphlib.palette import parse_color
from glyphlib.render import render

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("text", help="label text")
    p.add_argument("-c", "--color", default="orange", help="color name or #RRGGBB")
    p.add_argument("-g", "--gradient", help="second (bottom) color")
    p.add_argument("-o", "--out", help="output PNG")
    p.add_argument("-s", "--scale", type=int, default=1, help="scale of the standalone PNG")
    p.add_argument("--font", default=DEFAULT_FONT.stem,
                   choices=sorted(f.stem for f in DEFAULT_FONT.parent.glob("*.txt")))
    p.add_argument("--spacing", type=int, default=0)
    p.add_argument("--no-shadow", action="store_true")
    p.add_argument("--into", help="glyph sheet, e.g. glyph_E0.png")
    p.add_argument("--cell", help="cell: row and column in hex, e.g. A3")
    p.add_argument("--force", action="store_true", help="overwrite occupied cells")
    a = p.parse_args()
    if not a.text.strip():
        p.error("empty text")
    try:
        run(p, a)
    except ValueError as error:
        raise SystemExit(str(error))

def run(parser, args):
    bottom = parse_color(args.gradient) if args.gradient else None
    font = load_font(DEFAULT_FONT.with_name(f"{args.font}.txt"))
    label = render(args.text, parse_color(args.color), bottom, args.spacing, not args.no_shadow, font)
    if not args.into:
        out = args.out or "label.png"
        size = (label.width * args.scale, label.height * args.scale)
        label.resize(size, Image.NEAREST).save(out)
        print(out)
        return
    cell = args.cell or ""
    if len(cell) != 2 or any(c not in "0123456789abcdefABCDEF" for c in cell):
        parser.error("--into requires --cell, e.g. --cell A3")
    out = args.out or args.into  # without -o the sheet is updated in place
    chars = sheet.insert(label, args.into, cell, out, args.force)
    print(f"{out}: {' '.join(f'U+{ord(c):04X}' for c in chars)}")
    print(f"Copy this: {chars}")

if __name__ == "__main__":
    main()
