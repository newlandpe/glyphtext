#!/usr/bin/env python3
"""glyphtext — піксельні написи для glyph-сторінок Minecraft Bedrock. Потрібен Pillow."""
import argparse

from PIL import Image

from glyphlib import sheet
from glyphlib.palette import parse_color
from glyphlib.render import render

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("text", help="напис")
    p.add_argument("-c", "--color", default="orange", help="назва або #RRGGBB")
    p.add_argument("-g", "--gradient", help="другий (нижній) колір")
    p.add_argument("-o", "--out", help="вихідний PNG")
    p.add_argument("-s", "--scale", type=int, default=1, help="масштаб окремого PNG")
    p.add_argument("--spacing", type=int, default=0)
    p.add_argument("--no-shadow", action="store_true")
    p.add_argument("--into", help="сторінка гліфів, напр. glyph_E0.png")
    p.add_argument("--cell", help="клітинка: рядок і стовпець у hex, напр. A3")
    p.add_argument("--force", action="store_true", help="перезаписати зайняті клітинки")
    a = p.parse_args()
    if not a.text.strip():
        p.error("порожній напис")
    try:
        run(p, a)
    except ValueError as error:
        raise SystemExit(str(error))

def run(parser, args):
    bottom = parse_color(args.gradient) if args.gradient else None
    label = render(args.text, parse_color(args.color), bottom, args.spacing, not args.no_shadow)
    if not args.into:
        out = args.out or "label.png"
        size = (label.width * args.scale, label.height * args.scale)
        label.resize(size, Image.NEAREST).save(out)
        print(out)
        return
    cell = args.cell or ""
    if len(cell) != 2 or any(c not in "0123456789abcdefABCDEF" for c in cell):
        parser.error("з --into потрібен --cell, напр. --cell A3")
    out = args.out or args.into  # без -o сторінка оновлюється на місці
    chars = sheet.insert(label, args.into, cell, out, args.force)
    print(f"{out}: {' '.join(f'U+{ord(c):04X}' for c in chars)}")
    print(f"Для копіювання: {chars}")

if __name__ == "__main__":
    main()
