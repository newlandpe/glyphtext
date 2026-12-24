#!/usr/bin/env python3
"""glyphtext — pixel text labels for Minecraft Bedrock glyph sheets. Requires Pillow."""
import argparse

from PIL import Image

from glyphlib import sheet
from glyphlib.font import DEFAULT_FONT, ICONS_FILE, load_font
from glyphlib.palette import COLORS_FILE, load_colors, parse_color, save_color
from glyphlib.render import render
from glyphlib.shape import render_shape
from glyphlib.style import load_style, style_names

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("text", help="label text")
    p.add_argument("--style", default="label",
                   help=f"{', '.join(style_names())} or a path to a .json file")
    p.add_argument("-c", "--color", help="name from colors.json or #RRGGBB")
    p.add_argument("-g", "--gradient", help="second color of a gradient")
    p.add_argument("-e", "--edge", nargs="+", metavar="COLOR",
                   help="bottom edge of a shape; two colors make a gradient")
    p.add_argument("--colors", default=COLORS_FILE, help="colors file (default: colors.json)")
    p.add_argument("--save-color", metavar="NAME", help="save the -c color under a name")
    p.add_argument("-o", "--out", help="output PNG")
    p.add_argument("-s", "--scale", type=int, default=1, help="scale of the standalone PNG")
    p.add_argument("--font", choices=sorted(f.stem for f in DEFAULT_FONT.parent.glob("*.txt")))
    p.add_argument("--icon", choices=sorted(load_font(ICONS_FILE)),
                   help="icon before the text; text may be \"\"")
    p.add_argument("--spacing", type=int, default=0)
    shadows = p.add_mutually_exclusive_group()
    shadows.add_argument("--shadow", choices=("right", "below"),
                         help="shadow side, shape styles only")
    shadows.add_argument("--no-shadow", action="store_true")
    p.add_argument("--into", help="glyph sheet, e.g. glyph_E0.png")
    p.add_argument("--cell", help="cell: row and column in hex, e.g. A3")
    p.add_argument("--force", action="store_true", help="overwrite occupied cells")
    a = p.parse_args()
    if not a.text.strip():
        a.text = ""
    if not a.text and not a.icon:
        p.error("empty text")
    try:
        run(p, a)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))

def run(parser, args):
    if args.save_color and (not args.color or args.gradient):
        parser.error("--save-color requires -c without -g")
    style = load_style(args.style)
    colors = load_colors(args.colors)
    top = [parse_color(c, colors) for c in (args.color or style["color"], args.gradient) if c]
    edge = [parse_color(c, colors) for c in args.edge or []]
    if edge and "shape" not in style:
        parser.error("--edge works only with shape styles")
    if args.icon and "shape" not in style:
        parser.error("--icon works only with shape styles")
    if args.shadow:
        if "shape" not in style:
            parser.error("--shadow works only with shape styles")
        style["shadow"] = {args.shadow: "edge"}
    name = args.font or style["font"]
    font = load_font(DEFAULT_FONT.with_name(f"{name}.txt"))
    shadow = not args.no_shadow
    if "shape" in style:
        label = render_shape(args.text, style, top, font, args.spacing, shadow, edge,
                             load_font(ICONS_FILE).get(args.icon))
    else:
        label = render(args.text, top, None, args.spacing, shadow, font, style)
    if args.save_color:  # only after a successful render
        save_color(args.save_color, top[0], args.colors)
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
    chars = sheet.insert(label, args.into, cell, out, args.force, style["sheet_top"])
    print(f"{out}: {' '.join(f'U+{ord(c):04X}' for c in chars)}")
    print(f"Copy this: {chars}")

if __name__ == "__main__":
    main()
