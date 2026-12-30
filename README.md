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
| `--style` | `label` (default), `pill`, `badge`, `tag` or a path to a `.json` file |
| `-c`, `--color` | name from `colors.json` or `#RRGGBB` (default: set by the style) |
| `-g`, `--gradient` | second color of the gradient |
| `-o`, `--out` | output file |
| `-s`, `--scale` | scale of the standalone PNG |
| `--font` | `default`, `runes`, `compact`, `wide` or `classic` (default: set by the style) |
| `--icon` | icon from `icons.txt` before the text, shape styles only; use `""` as text for the icon alone |
| `--spacing` | extra space between letters, in pixels |
| `--shadow` | `right` or `below`: letter shadow, shape styles only |
| `--no-shadow` | disable the shadow |
| `--into` | glyph sheet to insert the label into |
| `--cell` | row and column of the cell in hex, e.g. `A3` |
| `--force` | overwrite occupied cells |

Colors: `red`, `orange`, `yellow`, `lime`, `green`, `aqua`, `cyan`, `blue`, `purple`, `pink`, `gray`, `white`.

## Styles and colors

A style says how to draw, a color says what to paint it with.

```bash
python3 glyphtext.py "Крамниця" --style label -c orange
python3 glyphtext.py "Модератор" --style pill -c cyan
python3 glyphtext.py "Спонсор" --style tag

# separate gradients for the face and the bottom edge
python3 glyphtext.py "YouTuber" --style pill -c "#cab9fc" -g "#ca6db0" -e "#099eef" "#ec52a3"

# name a color of your own
python3 glyphtext.py "VIP" --style pill -c "#35bcbc" --save-color teal
```

Each style is a file in `styles/`. Copy one, edit it and pass its name (or path) to `--style`. All keys of the copied style are required.

| Key | Description |
|---|---|
| `font` | font from `fonts/` |
| `color` | color used without `-c` |
| `gradient` | `vertical` or `horizontal` |
| `shadow` | `right` and `below`: brightness for letters, `"edge"` for shapes |
| `sheet_top` | offset from the top of a glyph sheet cell |
| `rows`, `gradient_rows` | brightness of the 7 letter rows, without and with a gradient |
| `highlight`, `bevel` | brightness of the top left pixel and of the stroke corners |
| `shape` | `left`, `middle`, `right` rows: `#` main color, `-` lower face, `=` edge, `.` empty. `middle` is repeated |
| `text` | text color on a shape |
| `edge_shade` | brightness of the edge |
| `text_top` | optional: rows between the top of a shape and the letters |
| `lower_shade` | optional: brightness of the `-` face |

The keys from `rows` to `bevel` are for letter styles, the last three for shapes. Named colors live in `colors.json`. Any color works with any style.

## Web interface

The same code runs in the browser through [Pyodide](https://pyodide.org). To try it locally:

```bash
python3 web/build.py
python3 -m http.server -d _site
```

Pushes to `main` deploy it to GitHub Pages (set **Settings → Pages → Source** to **GitHub Actions**).

## Font

Letters are drawn in `fonts/default.txt`: `#` is a pixel, `.` is empty space. To change a letter, edit its rows; no code changes are needed.

`--font runes` selects `fonts/runes.txt`, and `--font compact` selects the narrow letters from `fonts/compact.txt`. `--font wide` selects the 5-pixel wide letters from `fonts/wide.txt`. `--font classic` selects the proportional 5-row letters from `fonts/classic.txt`.

## Icons

Icons are drawn in `icons.txt` the same way as letters: a name after `=`, then 7 rows of `#` and `.`. An icon takes the text color.

```bash
python3 glyphtext.py "VIP" --style badge -c orange --icon crown

# rank badge, as in the chat below
python3 glyphtext.py "Admin" --style badge -c blue --icon wrench -o admin.png

# icon alone
python3 glyphtext.py "" --style badge -c blue --icon shield -o shield.png
```

Available icons: `bolt`, `check`, `coin`, `crown`, `diamond`, `flame`, `hammer`, `heart`, `pickaxe`, `play`, `shield`, `skull`, `star`, `sword`, `wrench`.

Badges with icons in the in-game chat:

![Rank badges with icons in the Minecraft chat](icons-preview.png)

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
