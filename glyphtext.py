#!/usr/bin/env python3
"""glyphtext — pixel text labels for Minecraft Bedrock glyph sheets. Requires Pillow."""
import argparse

from PIL import Image

from glyphlib import sheet
from glyphlib.font import DEFAULT_FONT, load_font
from glyphlib.palette import parse_color
from glyphlib.plate import (PLATE_TOP, STYLES_FILE, load_styles, render_plate,
                            save_style)
from glyphlib.render import render

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("text", help="label text")
    p.add_argument("-c", "--color", help="color name or #RRGGBB")
    p.add_argument("-g", "--gradient", help="bottom color; right color of a plate")
    p.add_argument("-o", "--out", help="output PNG")
    p.add_argument("-s", "--scale", type=int, default=1, help="scale of the standalone PNG")
    p.add_argument("--font", choices=sorted(f.stem for f in DEFAULT_FONT.parent.glob("*.txt")))
    p.add_argument("--plate", metavar="STYLE", help="draw a plate with this style")
    p.add_argument("--styles", default=STYLES_FILE, help="styles file (default: styles.json)")
    p.add_argument("--save-style", metavar="NAME",
                   help="save the plate style, with -c and -g applied, under a new name")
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

def load(name):
    return load_font(DEFAULT_FONT.with_name(f"{name}.txt"))

def plate_style(args):
    styles = load_styles(args.styles)
    if args.plate not in styles:
        raise ValueError(f"Unknown style: {args.plate}. Available: {', '.join(styles)}")
    style = dict(styles[args.plate])
    if args.color:
        style["top"] = [args.color, args.gradient] if args.gradient else args.color
        style.pop("bottom", None)  # derived from the new top color
    elif args.gradient:
        raise ValueError("With --plate, -g needs -c.")
    if args.font:
        style["font"] = args.font
    return style

def run(parser, args):
    if args.save_style and not args.plate:
        parser.error("--save-style requires --plate")
    if args.plate:
        style = plate_style(args)
        label = render_plate(args.text, style, args.spacing, not args.no_shadow)
        if args.save_style:  # only after the style has rendered successfully
            save_style(args.save_style, style, args.styles)
    else:
        bottom = parse_color(args.gradient) if args.gradient else None
        label = render(args.text, parse_color(args.color or "orange"), bottom,
                       args.spacing, not args.no_shadow, load(args.font or DEFAULT_FONT.stem))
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
    chars = sheet.insert(label, args.into, cell, out, args.force,
                         **({"top": PLATE_TOP} if args.plate else {}))
    print(f"{out}: {' '.join(f'U+{ord(c):04X}' for c in chars)}")
    print(f"Copy this: {chars}")

if __name__ == "__main__":
    main()
