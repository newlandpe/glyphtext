"""Drawing styles: one JSON file per style in styles/."""
import json
from pathlib import Path

STYLES_DIR = Path(__file__).resolve().parent.parent / "styles"
COMMON = {"font", "color", "gradient", "shadow", "sheet_top"}
LETTERS = COMMON | {"rows", "gradient_rows", "highlight", "bevel"}
SHAPE = COMMON | {"text", "edge_shade", "shape"}
SHAPE_OPTIONAL = {"text_top", "lower_shade", "tones"}

def style_names():
    return sorted(f.stem for f in STYLES_DIR.glob("*.json"))

def load_style(name):
    """Loads a style by its name or by the path to a .json file."""
    path = Path(name) if str(name).endswith(".json") else STYLES_DIR / f"{name}.json"
    try:
        style = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"Unknown style: {name}. Available: {', '.join(style_names())}")
    except json.JSONDecodeError as error:
        raise ValueError(f"Broken style {path}: {error}")
    keys = SHAPE if "shape" in style else LETTERS
    given = set(style) - (SHAPE_OPTIONAL if "shape" in style else set())
    if given != keys:
        wrong = ", ".join(sorted(given ^ keys))
        raise ValueError(f"Style {path}: missing or unknown keys: {wrong}")
    return style
