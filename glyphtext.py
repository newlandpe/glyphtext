#!/usr/bin/env python3
"""glyphtext — піксельні написи для glyph-сторінок Minecraft Bedrock. Потрібен Pillow."""
import argparse, sys
from PIL import Image

H = 7  # висота літери; ще 2 рядки зверху (Й, Ї, Ё) і 1 знизу (Ц, Щ, Д)
F = {}
def g(chars, rows, top="", bottom=""):
    for c in chars:
        F[c] = (rows.split(), top.split(), bottom.split())

O  = ".####. ##..## ##..## ##..## ##..## ##..## .####."
E_ = "##### ##... ##... ####. ##... ##... #####"
I_ = "## ## ## ## ## ## ##"
g("AА", ".####. ##..## ##..## ###### ##..## ##..## ##..##")
g("Б",  "##### ##... ##... ####. ##.## ##.## ####.")
g("BВ", "####. ##.## ##.## ####. ##.## ##.## ####.")
g("Г",  "##### ##... ##... ##... ##... ##... ##...")
g("Ґ",  "##### ##... ##... ##... ##... ##... ##...", "...## ...##")
g("Д",  "..###. .##.#. .##.#. .##.#. .##.#. .##.#. ######", "", "#....#")
g("EЕ", E_)
g("Ё",  E_, ".#.#.")
g("Є",  ".#### ##... ##... ####. ##... ##... .####")
g("Ж",  "##.##.## ##.##.## .######. ..####.. .######. ##.##.## ##.##.##")
g("З",  "####. ...## ...## .###. ...## ...## ####.")
g("И",  "##..## ##..## ##.### ###### ###.## ##..## ##..##")
g("Й",  "##..## ##..## ##.### ###### ###.## ##..## ##..##", "..##..")
g("IІ", I_)
g("Ї",  ".##. .##. .##. .##. .##. .##. .##.", "#..#")
g("KК", "##..## ##.##. ####.. ###... ####.. ##.##. ##..##")
g("Л",  "..### .#.## ##.## ##.## ##.## ##.## ##.##")
g("MМ", "##....## ###..### ######## ##.##.## ##....## ##....## ##....##")
g("HН", "##..## ##..## ##..## ###### ##..## ##..## ##..##")
g("OО0", O)
g("П",  "###### ##..## ##..## ##..## ##..## ##..## ##..##")
g("PР", "####. ##.## ##.## ####. ##... ##... ##...")
g("CС", ".#### ##... ##... ##... ##... ##... .####")
g("TТ", "###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##..")
g("У",  "##..## ##..## ##..## .##### ....## ...##. ####..")
g("Ф",  "..##.. .####. ##.#.# ##.#.# .####. ..##.. ..##..")
g("XХ", "##..## ##..## .####. ..##.. .####. ##..## ##..##")
g("Ц",  "##.##. ##.##. ##.##. ##.##. ##.##. ##.##. ######", "", ".....#")
g("Ч",  "##..## ##..## ##..## .##### ....## ....## ....##")
g("Ш",  "##.##.## " * 6 + "########")
g("Щ",  "##.##.##. " * 6 + "#########", "", "........#")
g("Ъ",  "###.. .##.. .##.. .###. .##.# .##.# .###.")
g("Ы",  "##...## ##...## ##...## ####.## ##.#.## ##.#.## ####.##")
g("Ь",  "##... ##... ##... ####. ##.## ##.## ####.")
g("Э",  "####. ...## ...## .#### ...## ...## ####.")
g("Ю",  "##..###. ##.##.## ##.##.## #####.## ##.##.## ##.##.## ##..###.")
g("Я",  ".##### ##..## ##..## .##### ..#.## .##.## ##..##")
g("D",  "####. ##.## ##.## ##.## ##.## ##.## ####.")
g("F",  "##### ##... ##... ####. ##... ##... ##...")
g("G",  ".##### ##.... ##.... ##.### ##..## ##..## .####.")
g("J",  "...## ...## ...## ...## ...## ##.## .###.")
g("L",  "##... ##... ##... ##... ##... ##... #####")
g("N",  "##..## ###.## ###### ##.### ##..## ##..## ##..##")
g("Q",  ".####. ##..## ##..## ##..## ##.### ##..#. .###.#")
g("R",  "####. ##.## ##.## ####. ###.. ##.## ##.##")
g("S",  ".#### ##... ##... .###. ...## ...## ####.")
g("U",  "##..## ##..## ##..## ##..## ##..## ##..## .####.")
g("V",  "##..## ##..## ##..## ##..## ##..## .####. ..##..")
g("W",  "##....## ##....## ##....## ##.##.## ######## ###..### ##....##")
g("Y",  "##..## ##..## .####. ..##.. ..##.. ..##.. ..##..")
g("Z",  "###### ....## ...##. ..##.. .##... ##.... ######")
g("1", ".##. ###. .##. .##. .##. .##. ####")
g("2", "####. ...## ...## .###. ##... ##... #####")
g("3", "####. ...## ...## .###. ...## ...## ####.")
g("4", "##.## ##.## ##.## ##### ...## ...## ...##")
g("5", "##### ##... ##... ####. ...## ...## ####.")
g("6", ".###. ##... ##... ####. ##.## ##.## .###.")
g("7", "##### ...## ...## ..##. .##.. .##.. .##..")
g("8", ".###. ##.## ##.## .###. ##.## ##.## .###.")
g("9", ".###. ##.## ##.## .#### ...## ...## .###.")
g(".", ".. .. .. .. .. ## ##")
g(",", ".. .. .. .. .. ## ##", "", ".#")
g(":", ".. ## ## .. ## ## ..")
g("!", "## ## ## ## ## .. ##")
g("?", "####. ...## ...## .##.. .##.. ..... .##..")
g("-", ".... .... .... #### .... .... ....")
g("+", "...... ..##.. ..##.. ###### ..##.. ..##.. ......")
g("/", "....## ....## ...##. ..##.. .##... ##.... ##....")
g("'’ʼ", "## ## #. .. .. .. ..")
g("*", "..... #.#.# .###. ##### .###. #.#.# .....")
g("<", "...## ..##. .##.. ##... .##.. ..##. ...##")
g(">", "##... .##.. ..##. ...## ..##. .##.. ##...")
g(" ", "... " * 7)

COLORS = dict(red="#e32200", orange="#ff8a00", yellow="#ffd30d", lime="#48e000",
    green="#00e369", aqua="#54fffc", cyan="#13d6ff", blue="#1f8fff", purple="#c814ff",
    pink="#f046c8", gray="#b4b4b4", white="#f0ffff")

def color(s):
    s = COLORS.get(s.lower(), s).lstrip("#")
    try:
        assert len(s) == 6
        return tuple(bytes.fromhex(s))
    except (AssertionError, ValueError):
        sys.exit(f"Невідомий колір: {s}. Є: {', '.join(COLORS)} або #RRGGBB")

def shade(c, k):
    if k > 1:  # освітлення
        return tuple(round(v + (255 - v) * (k - 1)) for v in c) + (255,)
    return tuple(round(v * k) for v in c) + (255,)

def render(text, c1, c2=None, spacing=0, shadow=True):
    glyphs = []
    for ch in text.upper():
        if ch not in F:
            sys.exit(f"Немає гліфа для символу: {ch!r}")
        glyphs.append(F[ch])
    widths = [len(r[0][0]) + 1 + spacing for r in glyphs]
    img = Image.new("RGBA", (sum(widths), H + 3))
    x = 0
    for (rows, top, bot), w in zip(glyphs, widths):
        face = set()
        for y0, part in ((2, rows), (2 - len(top), top), (2 + H, bot)):
            for y, row in enumerate(part):
                face |= {(i, y0 + y) for i, p in enumerate(row) if p == "#"}
        first = min(face, key=lambda p: (p[1] < 2, p[1], p[0]), default=None)
        for px, py in face:
            r = py - 2
            k = 1.0 if r < 2 else 0.87 if r < 5 else 0.64
            base = c1
            if c2:  # вертикальний градієнт
                t = min(max(r / (H - 1), 0), 1)
                base = tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))
                k = 1.0 if r < 5 else 0.8
            if (px, py) == first:
                k = 1.3
            elif r >= H - 1 and (px + 1, py) not in face and (px - 1, py) in face:
                k *= 0.6
            img.putpixel((x + px, py), shade(base, k))
        if shadow:
            low = max((p[1] for p in face), default=0)
            for px, py in face:
                for q in ((px + 1, py), (px, py + 1)):
                    if q not in face and q[1] <= low:
                        img.putpixel((x + q[0], q[1]), shade(c1, 0.22 if q[0] > px else 0.4))
        x += w
    return img

def into_sheet(label, path, cell, out, force):
    """Вставляє напис у клітинки сторінки; повертає символи для гри."""
    sheet = Image.open(path).convert("RGBA")
    size = sheet.width // 16
    try:
        page = int(path.rsplit("_", 1)[1].split(".")[0], 16)
    except (IndexError, ValueError):
        page = 0xE0
    row, col = int(cell[0], 16), int(cell[1], 16)
    scale = size // 64 or 1
    label = label.crop((0, 0, label.getbbox()[2], label.height))
    label = label.resize((label.width * scale, label.height * scale), Image.NEAREST)
    n = -(-label.width // size)
    if col + n > 16:
        sys.exit("Напис не вміщується в цей рядок, візьміть клітинку лівіше.")
    box = (col * size, row * size, (col + n) * size, (row + 1) * size)
    if sheet.crop(box).getbbox() and not force:
        sys.exit("Клітинки зайняті. Виберіть інші або додайте --force.")
    tile = Image.new("RGBA", (n * size, size))
    tile.paste(label, (0, 26 * scale))  # та сама базова лінія, що й в оригіналі
    sheet.paste(tile, box[:2])
    sheet.save(out)
    return "".join(chr(page * 256 + row * 16 + col + i) for i in range(n))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("text", help="напис")
    p.add_argument("-c", "--color", default="orange", help="назва або #RRGGBB")
    p.add_argument("-g", "--gradient", help="другий (нижній) колір")
    p.add_argument("-o", "--out", help="вихідний PNG")
    p.add_argument("-s", "--scale", type=int, default=1, help="масштаб окремого PNG")
    p.add_argument("--spacing", type=int, default=0)
    p.add_argument("--no-shadow", action="store_true")
    p.add_argument("--into", help="сторінка гліфів, напр. glyph_E0.png")
    p.add_argument("--cell", help="клітинка: рядок і стовпець у hex, напр. A3")
    p.add_argument("--force", action="store_true", help="перезаписати зайняті клітинки")
    a = p.parse_args()
    if not a.text.strip():
        p.error("порожній напис")
    img = render(a.text, color(a.color), color(a.gradient) if a.gradient else None,
                 a.spacing, not a.no_shadow)
    if a.into:
        if not a.cell or len(a.cell) != 2 or any(c not in "0123456789abcdefABCDEF" for c in a.cell):
            p.error("з --into потрібен --cell, напр. --cell A3")
        out = a.out or a.into  # без -o сторінка оновлюється на місці
        chars = into_sheet(img, a.into, a.cell, out, a.force)
        print(f"{out}: {' '.join(f'U+{ord(c):04X}' for c in chars)}")
        print(f"Для копіювання: {chars}")
    else:
        out = a.out or "label.png"
        img.resize((img.width * a.scale, img.height * a.scale), Image.NEAREST).save(out)
        print(out)

if __name__ == "__main__":
    main()
