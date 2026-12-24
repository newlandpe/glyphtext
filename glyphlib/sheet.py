"""Label insertion into a 16×16 glyph sheet."""
from pathlib import Path
from PIL import Image

GRID = 16
BASE_CELL = 64    # cell size the font is drawn for
TEXT_TOP = 26     # label offset from the top of the cell, as in the original
DEFAULT_PAGE = 0xE0

def page_number(path):
    try:
        return int(Path(path).stem.rsplit("_", 1)[1], 16)
    except (IndexError, ValueError):
        return DEFAULT_PAGE

def insert(label, path, cell, out, force=False, top=TEXT_TOP):
    """Saves the sheet with the label and returns the in-game characters."""
    sheet = Image.open(path).convert("RGBA")
    size = sheet.width // GRID
    scale = size // BASE_CELL or 1
    row, col = int(cell[0], 16), int(cell[1], 16)
    label = label.crop((0, 0, label.getbbox()[2], label.height))
    label = label.resize((label.width * scale, label.height * scale), Image.NEAREST)
    count = -(-label.width // size)  # ceiling division
    if col + count > GRID:
        raise ValueError("The label does not fit in this row, pick a cell further left.")
    box = (col * size, row * size, (col + count) * size, (row + 1) * size)
    if sheet.crop(box).getbbox() and not force:
        raise ValueError("The cells are occupied. Pick other cells or add --force.")
    tile = Image.new("RGBA", (count * size, size))
    tile.paste(label, (0, top * scale))
    sheet.paste(tile, box[:2])
    sheet.save(out)
    first = page_number(path) * 256 + row * GRID + col
    return "".join(chr(first + i) for i in range(count))
