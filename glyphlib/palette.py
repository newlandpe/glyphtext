"""Named colors from colors.json."""
import json
from pathlib import Path

COLORS_FILE = Path(__file__).resolve().parent.parent / "colors.json"

def load_colors(path=COLORS_FILE):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"No colors file: {path}")
    except json.JSONDecodeError as error:
        raise ValueError(f"Broken colors file {path}: {error}")

COLORS = load_colors()

def parse_color(value, colors=COLORS):
    code = colors.get(value.lower(), value).lstrip("#")
    try:
        if len(code) != 6:
            raise ValueError
        return tuple(bytes.fromhex(code))
    except ValueError:
        raise ValueError(f"Unknown color: {value}. Available: {', '.join(colors)} or #RRGGBB")

def save_color(name, color, path=COLORS_FILE):
    """Adds or replaces a named color."""
    colors = load_colors(path) if Path(path).exists() else {}
    colors[name.lower()] = "#" + bytes(color).hex()
    Path(path).write_text(json.dumps(colors, indent=2) + "\n", encoding="utf-8")

def shade(color, factor):
    """Darkens (factor < 1) or lightens (factor > 1) a color."""
    if factor > 1:
        return tuple(round(v + (255 - v) * (factor - 1)) for v in color) + (255,)
    return tuple(round(v * factor) for v in color) + (255,)
