"""Вставка напису в гліф-сторінку 16×16."""
from pathlib import Path
from PIL import Image

GRID = 16
BASE_CELL = 64    # розмір клітинки, під який намальований шрифт
TEXT_TOP = 26     # відступ напису від верху клітинки, як в оригіналі
DEFAULT_PAGE = 0xE0

def page_number(path):
    try:
        return int(Path(path).stem.rsplit("_", 1)[1], 16)
    except (IndexError, ValueError):
        return DEFAULT_PAGE

def insert(label, path, cell, out, force=False):
    """Зберігає сторінку з написом і повертає символи для гри."""
    sheet = Image.open(path).convert("RGBA")
    size = sheet.width // GRID
    scale = size // BASE_CELL or 1
    row, col = int(cell[0], 16), int(cell[1], 16)
    label = label.crop((0, 0, label.getbbox()[2], label.height))
    label = label.resize((label.width * scale, label.height * scale), Image.NEAREST)
    count = -(-label.width // size)  # ділення з округленням угору
    if col + count > GRID:
        raise ValueError("Напис не вміщується в цей рядок, візьміть клітинку лівіше.")
    box = (col * size, row * size, (col + count) * size, (row + 1) * size)
    if sheet.crop(box).getbbox() and not force:
        raise ValueError("Клітинки зайняті. Виберіть інші або додайте --force.")
    tile = Image.new("RGBA", (count * size, size))
    tile.paste(label, (0, TEXT_TOP * scale))
    sheet.paste(tile, box[:2])
    sheet.save(out)
    first = page_number(path) * 256 + row * GRID + col
    return "".join(chr(first + i) for i in range(count))
