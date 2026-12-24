"""Rank plates: white text on a colored pill, described by styles in styles.json."""
import json
from pathlib import Path

from PIL import Image

from .font import ACCENT_ROWS, BODY_HEIGHT, load_font
from .palette import parse_color
from .render import layout

STYLES_FILE = Path(__file__).resolve().parent.parent / "styles.json"
PLATE_TOP = 29   # plate offset from the top of a glyph sheet cell
SHADE = 0.8      # brightness of the bottom edge when a style does not set it
DEFAULTS = {"text": "#ffffff", "padding": 4, "rounded": True, "font": "compact"}
KEYS = {"top", "bottom", *DEFAULTS}

def load_styles(path=STYLES_FILE):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"No styles file: {path}")
    except json.JSONDecodeError as error:
        raise ValueError(f"Broken styles file {path}: {error}")

def save_style(name, style, path=STYLES_FILE):
    """Adds or replaces one style, keeping one style per line."""
    styles = load_styles(path) if Path(path).exists() else {}
    styles[name] = style
    lines = [f"  {json.dumps(key)}: {json.dumps(value)}" for key, value in styles.items()]
    Path(path).write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")

def gradient(value):
    """A color or a list of colors (left to right) turned into color stops."""
    return [parse_color(c) for c in ([value] if isinstance(value, str) else value)]

def mix(stops, t):
    if len(stops) == 1:
        return stops[0] + (255,)
    position = t * (len(stops) - 1)
    i = min(int(position), len(stops) - 2)
    return tuple(round(a + (b - a) * (position - i))
                 for a, b in zip(stops[i], stops[i + 1])) + (255,)

def text_pixels(text, font, spacing):
    glyphs = []
    for char in text.upper():
        if char not in font:
            raise ValueError(f"No glyph for character: {char!r}")
        glyphs.append(font[char])
    pixels, width = set(), 0
    for offset, glyph in zip(layout(glyphs, spacing), glyphs):
        pixels |= {(offset + x, y - ACCENT_ROWS) for x, y in glyph.pixels()}
        width = max(width, offset + glyph.width)
    if any(not 0 <= y < BODY_HEIGHT for _, y in pixels):
        raise ValueError("This font is too tall for a plate, use the compact font.")
    return pixels, width

def render_plate(text, style, spacing=0, shadow=True, font=None):
    unknown = set(style) - KEYS
    if unknown or "top" not in style:
        raise ValueError(f"A style needs 'top' and may have: {', '.join(sorted(KEYS))}")
    style = {**DEFAULTS, **style}
    top = gradient(style["top"])
    bottom = (gradient(style["bottom"]) if "bottom" in style
              else [tuple(round(v * SHADE) for v in c) for c in top])
    font = font or load_font(STYLES_FILE.parent / "fonts" / f"{style['font']}.txt")
    pixels, text_width = text_pixels(text, font, spacing)

    padding = style["padding"]
    width = text_width + 2 * padding
    image = Image.new("RGBA", (width, BODY_HEIGHT))
    t = lambda x: x / max(width - 1, 1)
    for x in range(width):
        for y in range(BODY_HEIGHT):
            if style["rounded"] and y == 0 and x in (0, width - 1):
                continue
            image.putpixel((x, y), mix(bottom if y == BODY_HEIGHT - 1 else top, t(x)))
    letters = {(x + padding, y) for x, y in pixels}
    if shadow:
        for x, y in letters:
            if (x + 1, y) not in letters and x + 1 < width:
                image.putpixel((x + 1, y), mix(bottom, t(x)))
    color = parse_color(style["text"]) + (255,)
    for spot in letters:
        if 0 <= spot[0] < width:
            image.putpixel(spot, color)
    return image
