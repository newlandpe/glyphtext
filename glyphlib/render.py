"""Label drawing: letter fill and shadow."""
from PIL import Image
from . import palette
from .font import ACCENT_ROWS, BODY_HEIGHT, LINE_HEIGHT, load_font
from .style import load_style

def mix(stops, t):
    """Color at position t (0..1) of a list of color stops."""
    if len(stops) == 1:
        return stops[0]
    position = min(max(t, 0), 1) * (len(stops) - 1)
    i = min(int(position), len(stops) - 2)
    return tuple(round(a + (b - a) * (position - i)) for a, b in zip(stops[i], stops[i + 1]))

def color_at(x, y, width, stops, style):
    if style["gradient"] == "horizontal":
        return mix(stops, x / max(width - 1, 1))
    return mix(stops, (y - ACCENT_ROWS) / (BODY_HEIGHT - 1))

def draw_glyph(image, offset, pixels, stops, style):
    highlight = min(pixels, key=lambda p: (p[1] < ACCENT_ROWS, p[1], p[0]), default=None)
    rows = style["gradient_rows" if len(stops) > 1 else "rows"]
    for x, y in pixels:
        factor = rows[min(max(y - ACCENT_ROWS, 0), len(rows) - 1)]
        if (x, y) == highlight:
            factor = style["highlight"]
        elif (y - ACCENT_ROWS >= BODY_HEIGHT - 1
              and (x + 1, y) not in pixels and (x - 1, y) in pixels):
            factor *= style["bevel"]
        base = color_at(offset + x, y, image.width, stops, style)
        image.putpixel((offset + x, y), palette.shade(base, factor))

def shadow_cells(pixels, right=None, below=None):
    """Shadow positions with their brightness, in drawing order."""
    lowest = max((y for _, y in pixels), default=0)
    for x, y in pixels:
        for (sx, sy), factor in (((x + 1, y), right), ((x, y + 1), below)):
            if (sx, sy) not in pixels and sy <= lowest:
                yield (sx, sy), factor

def draw_shadow(image, offset, pixels, stops, style):
    for (x, y), factor in shadow_cells(pixels, **style["shadow"]):
        if factor is not None:
            base = (color_at(offset + x, y, image.width, stops, style)
                    if style["gradient"] == "horizontal" else stops[0])
            image.putpixel((offset + x, y), palette.shade(base, factor))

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

def glyphs_for(text, font):
    glyphs = []
    for char in text.upper():
        if char not in font:
            raise ValueError(f"No glyph for character: {char!r}")
        glyphs.append(font[char])
    return glyphs

def render(text, top_color, bottom_color=None, spacing=0, shadow=True, font=None,
           style=None):
    """Draws letters. top_color is one color or a list of gradient stops."""
    style = style or load_style("label")
    font = font or load_font()
    stops = top_color if isinstance(top_color, list) else [top_color]
    if bottom_color:
        stops = [stops[0], bottom_color]
    glyphs = glyphs_for(text, font)
    offsets = layout(glyphs, spacing)
    width = max((x + g.width + 1 + spacing for x, g in zip(offsets, glyphs)), default=0)
    image = Image.new("RGBA", (width, LINE_HEIGHT))
    placed = [(x, g.pixels()) for x, g in zip(offsets, glyphs)]
    # All shadows first, so that no shadow covers a neighbouring letter.
    if shadow:
        for offset, pixels in placed:
            draw_shadow(image, offset, pixels, stops, style)
    for offset, pixels in placed:
        draw_glyph(image, offset, pixels, stops, style)
    return image
