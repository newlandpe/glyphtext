"""Browser entry points around glyphlib, called from app.js."""
import json
from io import BytesIO
from pathlib import Path

from PIL import Image

from glyphlib import sheet
from glyphlib.font import ICONS_FILE, load_font
from glyphlib.palette import COLORS, parse_color
from glyphlib.render import render
from glyphlib.shape import render_shape
from glyphlib.style import load_style, style_names

def colors():
    """JSON keeps the order and does not depend on Pyodide's dict conversion."""
    return json.dumps(list(COLORS.items()))

def styles():
    return json.dumps(style_names())

def icons():
    return json.dumps(list(dict.fromkeys(load_font(ICONS_FILE))))

def make_label(text, style_name, color, gradient, edge, spacing, shadow, font, icon="",
               shadow_side=""):
    """edge is "" or two comma separated colors; an empty font means the style's own."""
    style = load_style(style_name)
    icon = load_font(ICONS_FILE).get(icon) if "shape" in style else None
    if not text.strip():
        if not icon:
            raise ValueError("Empty text")
        text = ""
    if shadow_side and "shape" in style:
        style["shadow"] = {shadow_side: "edge"}
    stops = [parse_color(c) for c in (color, gradient) if c]
    font = load_font(Path("fonts") / f"{font or style['font']}.txt")
    if "shape" not in style:
        return render(text, stops, None, spacing, shadow, font, style)
    edge_stops = [parse_color(c) for c in edge.split(",") if c]
    return render_shape(text, style, stops, font, spacing, shadow, edge_stops, icon)

def has_shape(style_name):
    return "shape" in load_style(style_name)

def png(label, scale):
    size = (label.width * scale, label.height * scale)
    buffer = BytesIO()
    label.resize(size, Image.NEAREST).save(buffer, "PNG")
    return buffer.getvalue()

def insert(label, data, name, cell, force, style_name):
    """Return the updated sheet bytes and the in-game characters."""
    # The file name is kept because it defines the glyph page (glyph_E1.png).
    path = Path("/tmp") / Path(name).name
    path.write_bytes(data)
    chars = sheet.insert(label, path, cell, path, force,
                         load_style(style_name)["sheet_top"])
    return path.read_bytes(), chars
