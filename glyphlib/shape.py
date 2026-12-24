"""Text on a shape drawn in a style file (pills and the like)."""
from PIL import Image

from .font import ACCENT_ROWS, BODY_HEIGHT
from .palette import parse_color
from .render import glyphs_for, layout, mix

def render_shape(text, style, top, font, spacing=0, shadow=True,
                 edge=None):
    """'#' in the shape is the main color, '=' is the edge color, '.' is empty."""
    glyphs = glyphs_for(text, font)
    pixels, text_width = set(), 0
    for offset, glyph in zip(layout(glyphs, spacing), glyphs):
        pixels |= {(offset + x, y - ACCENT_ROWS) for x, y in glyph.pixels()}
        text_width = max(text_width, offset + glyph.width)
    if any(not 0 <= y < BODY_HEIGHT for _, y in pixels):
        raise ValueError("This font is too tall for the shape, use the compact font.")

    shape = style["shape"]
    padding, end = len(shape["left"][0]), len(shape["right"][0])
    width = padding + text_width + end
    image = Image.new("RGBA", (width, len(shape["left"])))
    edge = edge or [tuple(round(v * style["edge_shade"]) for v in c) for c in top]

    def color(stops, x, y):
        horizontal = style["gradient"] == "horizontal"
        t = x / max(width - 1, 1) if horizontal else y / max(image.height - 1, 1)
        return mix(stops, t) + (255,)

    for y, (left, middle, right) in enumerate(zip(shape["left"], shape["middle"],
                                                  shape["right"])):
        row = left + (middle * text_width)[:text_width] + right
        for x, mark in enumerate(row):
            if mark != ".":
                image.putpixel((x, y), color(edge if mark == "=" else top, x, y))

    letters = {(x + padding, y) for x, y in pixels if x + padding < width}
    if shadow:
        for x, y in letters:
            for side, spot in (("right", (x + 1, y)), ("below", (x, y + 1))):
                if (side in style["shadow"] and spot not in letters
                        and spot[0] < width and spot[1] < image.height):
                    image.putpixel(spot, color(edge, x, y))
    for spot in letters:
        image.putpixel(spot, parse_color(style["text"]) + (255,))
    return image
