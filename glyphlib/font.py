"""Завантаження шрифту з текстового файлу."""
from dataclasses import dataclass, field
from pathlib import Path

BODY_HEIGHT = 7
ACCENT_ROWS = 2     # місце над літерою (Й, Ї, Ё, Ґ)
DESCENDER_ROWS = 1  # місце під літерою (Ц, Щ, Д)
LINE_HEIGHT = ACCENT_ROWS + BODY_HEIGHT + DESCENDER_ROWS
DEFAULT_FONT = Path(__file__).resolve().parent.parent / "fonts" / "default.txt"

@dataclass
class Glyph:
    body: list = field(default_factory=list)
    above: list = field(default_factory=list)
    below: list = field(default_factory=list)

    @property
    def width(self):
        return len(self.body[0])

    def pixels(self):
        """Координати пікселів літери відносно верху рядка."""
        parts = ((ACCENT_ROWS, self.body),
                 (ACCENT_ROWS - len(self.above), self.above),
                 (ACCENT_ROWS + BODY_HEIGHT, self.below))
        result = set()
        for top, rows in parts:
            for y, row in enumerate(rows):
                result |= {(x, top + y) for x, mark in enumerate(row) if mark == "#"}
        return result

def load_font(path=DEFAULT_FONT):
    font, glyph = {}, None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("# "):
            continue
        if line.startswith("= "):
            glyph = Glyph()
            for name in line[2:].split():
                font[" " if name == "SPACE" else name] = glyph
        elif line.startswith("^"):
            glyph.above.append(line[1:])
        elif line.startswith("_"):
            glyph.below.append(line[1:])
        else:
            glyph.body.append(line)
    return font
