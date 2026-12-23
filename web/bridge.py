"""Browser entry points around glyphlib, called from app.js."""
import json
from io import BytesIO
from pathlib import Path

from PIL import Image

from glyphlib import sheet
from glyphlib.font import load_font
from glyphlib.palette import COLORS, parse_color
from glyphlib.render import render

def colors():
    """JSON keeps the order and does not depend on Pyodide's dict conversion."""
    return json.dumps(list(COLORS.items()))

def make_label(text, color, gradient, spacing, shadow, font):
    if not text.strip():
        raise ValueError("Empty text")
    bottom = parse_color(gradient) if gradient else None
    return render(text, parse_color(color), bottom, spacing, shadow,
                  load_font(Path("fonts") / f"{font}.txt"))

def png(label, scale):
    size = (label.width * scale, label.height * scale)
    buffer = BytesIO()
    label.resize(size, Image.NEAREST).save(buffer, "PNG")
    return buffer.getvalue()

def insert(label, data, name, cell, force):
    """Return the updated sheet bytes and the in-game characters."""
    # The file name is kept because it defines the glyph page (glyph_E1.png).
    path = Path("/tmp") / Path(name).name
    path.write_bytes(data)
    chars = sheet.insert(label, path, cell, path, force)
    return path.read_bytes(), chars
