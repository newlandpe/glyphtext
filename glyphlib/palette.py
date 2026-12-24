"""Named colors from colors.json."""
import json
from pathlib import Path

COLORS_FILE = Path(__file__).resolve().parent.parent / "colors.json"

def load_colors(path=COLORS_FILE):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return {"basic": data.get("basic", {}), "sets": data.get("sets", {})}
    except FileNotFoundError:
        raise ValueError(f"No colors file: {path}")
    except json.JSONDecodeError as error:
        raise ValueError(f"Broken colors file {path}: {error}")

COLORS = load_colors()["basic"]

def parse_color(value):
    code = COLORS.get(value.lower(), value).lstrip("#")
    try:
        if len(code) != 6:
            raise ValueError
        return tuple(bytes.fromhex(code))
    except ValueError:
        raise ValueError(f"Unknown color: {value}. Available: {', '.join(COLORS)} or #RRGGBB")

def resolve(name, colors):
    """Returns the main and edge gradient stops of a color; the edge may be None."""
    entry = colors["sets"].get(name) or {"top": colors["basic"].get(name.lower(), name)}
    stops = lambda v: [parse_color(c) for c in ([v] if isinstance(v, str) else v)]
    return stops(entry["top"]), stops(entry["bottom"]) if "bottom" in entry else None

def save_color(name, stops, path=COLORS_FILE):
    """Adds or replaces a color set, keeping one color per line."""
    data = load_colors(path) if Path(path).exists() else {"basic": {}, "sets": {}}
    codes = ["#" + bytes(c).hex() for c in stops]
    data["sets"][name] = {"top": codes[0] if len(codes) == 1 else codes}
    sections = []
    for section, entries in data.items():
        lines = ",\n".join(f"    {json.dumps(k)}: {json.dumps(v)}" for k, v in entries.items())
        sections.append(f"  {json.dumps(section)}: {{\n{lines}\n  }}")
    Path(path).write_text("{\n" + ",\n".join(sections) + "\n}\n", encoding="utf-8")

def shade(color, factor):
    """Darkens (factor < 1) or lightens (factor > 1) a color."""
    if factor > 1:
        return tuple(round(v + (255 - v) * (factor - 1)) for v in color) + (255,)
    return tuple(round(v * factor) for v in color) + (255,)
