# glyphtext

[![Deploy web interface](https://github.com/newlandpe/glyphtext/actions/workflows/deploy.yml/badge.svg)](https://github.com/newlandpe/glyphtext/actions/workflows/deploy.yml)

A CLI generator of pixel text labels for Minecraft: Bedrock Edition glyph sheets. It supports the Ukrainian, English and Russian alphabets, digits and basic punctuation. Text is always rendered in uppercase.

![glyphtext label examples](preview.png)

## Installation

Requires Python 3 and Pillow:

```bash
pip install pillow
```

## Usage

```bash
# standalone PNG, scaled up 8 times
python3 glyphtext.py "Крамниця" -c orange -s 8 -o shop.png

# vertical gradient
python3 glyphtext.py "VIP" -c "#ffd30d" -g "#ff4000" -o vip.png

# insert into a glyph sheet
python3 glyphtext.py "Крамниця" -c cyan --into glyph_E0.png --cell 31
```

## Options

| Option | Description |
|---|---|
| `-c`, `--color` | color name or `#RRGGBB` (default: `orange`) |
| `-g`, `--gradient` | bottom color of the gradient |
| `-o`, `--out` | output file |
| `-s`, `--scale` | scale of the standalone PNG |
| `--font` | `default`, `runes` or `compact` (default: `default`) |
| `--spacing` | extra space between letters, in pixels |
| `--no-shadow` | disable the shadow |
| `--into` | glyph sheet to insert the label into |
| `--cell` | row and column of the cell in hex, e.g. `A3` |
| `--force` | overwrite occupied cells |

Colors: `red`, `orange`, `yellow`, `lime`, `green`, `aqua`, `cyan`, `blue`, `purple`, `pink`, `gray`, `white`.

## Plates

```bash
python3 glyphtext.py "Модератор" --plate moderator -s 8 -o mod.png

# make your own style from an existing one and save it
python3 glyphtext.py "VIP" --plate player -c "#ffd30d" -g "#ff4000" --save-style vip

# insert a plate into a glyph sheet
python3 glyphtext.py "VIP" --plate vip --into glyph_E8.png --cell 20
```

Styles live in `styles.json`, one per line. Only `top` is required:

| Key | Description | Default |
|---|---|---|
| `top` | a color, or a list of colors for a left to right gradient | |
| `bottom` | bottom edge and text shadow | darker `top` |
| `text` | text color | `#ffffff` |
| `padding` | space left and right of the text, in pixels | `4` |
| `rounded` | cut the top corners | `true` |
| `font` | font from `fonts/`, it has to fit a plate | `compact` |

Use `--styles my.json` to keep your styles in a separate file. Plates have no web interface yet.

## Web interface

The same code runs in the browser through [Pyodide](https://pyodide.org). To try it locally:

```bash
python3 web/build.py
python3 -m http.server -d _site
```

Pushes to `main` deploy it to GitHub Pages (set **Settings → Pages → Source** to **GitHub Actions**).

## Font

Letters are drawn in `fonts/default.txt`: `#` is a pixel, `.` is empty space. To change a letter, edit its rows; no code changes are needed.

`--font runes` selects `fonts/runes.txt`, and `--font compact` selects the narrow letters from `fonts/compact.txt`.

## Glyph sheets

A sheet is a grid of 16×16 cells. Cell `31` in `glyph_E0.png` corresponds to the character `U+E031`. A long label takes several consecutive cells, and the program prints all the characters you need.

> [!WARNING]
> Without `-o`, `--into` modifies the sheet in place. Make a backup first.

## Contributing

Contributions are welcome and appreciated! Here's how you can contribute:

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

Please make sure to update tests as appropriate and adhere to the existing coding style.

## License

This project is licensed under the CSSM Unlimited License v2.0 (CSSM-ULv2). See the [LICENSE](LICENSE) file for details.
