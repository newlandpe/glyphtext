"""Text on a shape drawn in a style file (pills and the like)."""
from PIL import Image

from .font import ACCENT_ROWS, BODY_HEIGHT
from .palette import parse_color
from .render import glyphs_for, layout, mix

def render_shape(text, style, top, font, spacing=0, shadow=True,
                 edge=None, icon=None):
    """'#' in the shape is the main color, '-' is the lower face, '=' is the edge,
    '.' is empty.
    icon is a glyph from icons.txt, drawn before the text."""
    glyphs = glyphs_for(text, font)
    pixels, text_width = set(), 0
    for offset, glyph in zip(layout(glyphs, spacing), glyphs):
        pixels |= {(offset + x, y - ACCENT_ROWS) for x, y in glyph.pixels()}
        text_width = max(text_width, offset + glyph.width)
    text_top = style.get("text_top", 0)
    if any(not 0 <= y < BODY_HEIGHT for _, y in pixels):
        raise ValueError("This font is too tall for the shape, use the compact font.")

    shape = style["shape"]
    mark_pixels, content_width = set(), text_width
    if icon:
        top_row = (len(shape["left"]) - len(icon.body)) // 2
        if top_row < 1:
            raise ValueError("This shape is too low for an icon, use the badge style.")
        mark_pixels = {(x, top_row + y) for y, row in enumerate(icon.body)
                       for x, mark in enumerate(row) if mark == "#"}
        indent = icon.width + 2 if text_width else icon.width  # 2px before the text
        pixels = {(indent + x, y) for x, y in pixels}
        content_width = indent + text_width
    padding, end = len(shape["left"][0]), len(shape["right"][0])
    width = padding + content_width + end
    image = Image.new("RGBA", (width, len(shape["left"])))
    def darkened(factor):
        return [tuple(round(v * factor) for v in c) for c in top]

    lower = darkened(style.get("lower_shade", 1))
    edge = edge or darkened(style["edge_shade"])

    def color(stops, x, y):
        horizontal = style["gradient"] == "horizontal"
        t = x / max(width - 1, 1) if horizontal else y / max(image.height - 1, 1)
        return mix(stops, t) + (255,)

    for y, (left, middle, right) in enumerate(zip(shape["left"], shape["middle"],
                                                  shape["right"])):
        row = left + (middle * content_width)[:content_width] + right
        for x, mark in enumerate(row):
            if mark != ".":
                stops = {"=": edge, "-": lower}.get(mark, top)
                image.putpixel((x, y), color(stops, x, y))

    letters = {(x + padding, y + text_top) for x, y in pixels if x + padding < width}
    letters |= {(x + padding, y) for x, y in mark_pixels}
    if shadow:
        for x, y in letters:
            for side, spot in (("right", (x + 1, y)), ("below", (x, y + 1))):
                if (side in style["shadow"] and spot not in letters
                        and spot[0] < width and spot[1] < image.height):
                    image.putpixel(spot, color(edge, x, y))
    for spot in letters:
        image.putpixel(spot, parse_color(style["text"]) + (255,))
    return image
