"""Label drawing: letter fill and shadow."""
from PIL import Image
from . import palette
from .font import ACCENT_ROWS, BODY_HEIGHT, LINE_HEIGHT, load_font

def fill_color(x, y, pixels, top_color, bottom_color):
    row = y - ACCENT_ROWS
    if bottom_color:
        t = min(max(row / (BODY_HEIGHT - 1), 0), 1)
        base = tuple(round(a + (b - a) * t) for a, b in zip(top_color, bottom_color))
        factor = palette.TOP if row < 5 else palette.GRADIENT_BOTTOM
    else:
        base = top_color
        factor = palette.TOP if row < 2 else palette.MIDDLE if row < 5 else palette.BOTTOM
    return base, factor

def draw_glyph(image, offset, pixels, top_color, bottom_color):
    highlight = min(pixels, key=lambda p: (p[1] < ACCENT_ROWS, p[1], p[0]), default=None)
    for x, y in pixels:
        base, factor = fill_color(x, y, pixels, top_color, bottom_color)
        if (x, y) == highlight:
            factor = palette.HIGHLIGHT
        elif (y - ACCENT_ROWS >= BODY_HEIGHT - 1
              and (x + 1, y) not in pixels and (x - 1, y) in pixels):
            factor *= palette.BEVEL
        image.putpixel((offset + x, y), palette.shade(base, factor))

def draw_shadow(image, offset, pixels, color):
    lowest = max((y for _, y in pixels), default=0)
    for x, y in pixels:
        neighbours = (((x + 1, y), palette.SHADOW_RIGHT), ((x, y + 1), palette.SHADOW_BELOW))
        for (sx, sy), factor in neighbours:
            if (sx, sy) not in pixels and sy <= lowest:
                image.putpixel((offset + sx, sy), palette.shade(color, factor))

def render(text, top_color, bottom_color=None, spacing=0, shadow=True, font=None):
    font = font or load_font()
    glyphs = []
    for char in text.upper():
        if char not in font:
            raise ValueError(f"No glyph for character: {char!r}")
        glyphs.append(font[char])
    advances = [g.width + 1 + spacing for g in glyphs]  # +1 is the shadow column
    image = Image.new("RGBA", (sum(advances), LINE_HEIGHT))
    offset = 0
    for glyph, advance in zip(glyphs, advances):
        pixels = glyph.pixels()
        draw_glyph(image, offset, pixels, top_color, bottom_color)
        if shadow:
            draw_shadow(image, offset, pixels, top_color)
        offset += advance
    return image
