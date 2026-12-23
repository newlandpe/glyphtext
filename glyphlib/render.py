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

def shadow_cells(pixels):
    """Shadow positions with their brightness, in drawing order."""
    lowest = max((y for _, y in pixels), default=0)
    for x, y in pixels:
        neighbours = (((x + 1, y), palette.SHADOW_RIGHT), ((x, y + 1), palette.SHADOW_BELOW))
        for (sx, sy), factor in neighbours:
            if (sx, sy) not in pixels and sy <= lowest:
                yield (sx, sy), factor

def draw_shadow(image, offset, pixels, color):
    for (x, y), factor in shadow_cells(pixels):
        image.putpixel((offset + x, y), palette.shade(color, factor))

def reserved_cells(glyph, pixels):
    """Cells of a glyph that the next letter must not touch."""
    free = glyph.free_cells()
    # The shadow column is free wherever the cell before it is free.
    free |= {(glyph.width, y) for x, y in free if x == glyph.width - 1}
    box = {(x, y) for x in range(glyph.width + 1) for y in range(LINE_HEIGHT)}
    return (box - free) | pixels | {cell for cell, _ in shadow_cells(pixels)}

def layout(glyphs, spacing=0):
    """Return the x offset of every glyph, tucking letters into free cells."""
    offsets, reserved, ink = [], set(), set()
    previous = None
    for glyph in glyphs:
        pixels = glyph.pixels()
        free = glyph.free_cells()
        guarded = {(x, y) for x in range(glyph.width) for y in range(LINE_HEIGHT)} - free

        def fits(left):
            return (not any((left + x, y) in reserved for x, y in pixels)
                    and not any((left + x, y) in ink for x, y in guarded))

        offset = 0
        if previous:
            left = offsets[-1] + previous.width + 1
            # A space has no pixels and always keeps its full width.
            while pixels and left - 1 > offsets[-1] and fits(left - 1):
                left -= 1
            offset = left + spacing
        offsets.append(offset)
        reserved |= {(offset + x, y) for x, y in reserved_cells(glyph, pixels)}
        ink |= {(offset + x, y) for x, y in pixels}
        previous = glyph
    return offsets

def render(text, top_color, bottom_color=None, spacing=0, shadow=True, font=None):
    font = font or load_font()
    glyphs = []
    for char in text.upper():
        if char not in font:
            raise ValueError(f"No glyph for character: {char!r}")
        glyphs.append(font[char])
    offsets = layout(glyphs, spacing)
    width = max((x + g.width + 1 + spacing for x, g in zip(offsets, glyphs)), default=0)
    image = Image.new("RGBA", (width, LINE_HEIGHT))
    placed = [(x, g.pixels()) for x, g in zip(offsets, glyphs)]
    # All shadows first, so that no shadow covers a neighbouring letter.
    if shadow:
        for offset, pixels in placed:
            draw_shadow(image, offset, pixels, top_color)
    for offset, pixels in placed:
        draw_glyph(image, offset, pixels, top_color, bottom_color)
    return image
