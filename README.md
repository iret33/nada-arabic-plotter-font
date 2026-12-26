# ندى · Nada

خط عربي خفيف مستوحى من الملاحظات اليومية. افتح ملف [المحرر](docs/index.html) في المتصفح، واكتب رسالتك، ثم نزّلها بصيغة SVG للرسم بالقلم.

![A morning note drawn with Nada Dash](docs/specimen.png)

Nada is an Arabic handwriting font for pen plotters. Try **Nada Dash** for quick slanted dots, or **Nada Regular** for tiny square dots. The Arabic letterforms use hand-placed cubic curves, a slight lean and low, sweeping bowls.

## Try it

* Download [the standalone editor](docs/index.html) and open it locally. Type Arabic, preview the pen order, and download SVG. Try a 0.3 mm pen at 8–10 mm alef height.
* Install [Nada Dash](fonts/Nada-Dash.otf) or [Nada Regular](fonts/Nada-Regular.otf) for desktop typography in Arabic-aware apps. These are outlined fonts. For plotting use the editor or CLI so the pen follows the centreline.
* The SVG fonts and JSON in fonts/ provide raw drawing data. Use the included shaper for joining, lam-alef, diacritics and bidirectional numbers. Latin prose is outside the font's coverage.
* For Inkscape, unpack inkscape/hershey-text-arabic.zip into the user extensions directory and restart. This adaptation shares its folder name with Masar. Use one at a time.

## Command line

Python 3.9+ from the project root.

```sh
python -m pip install .
nada "صباح الخير" --dots dash --size 10 -o morning.svg
nada --help
```

## Development

Edit src/nada/glyphs.py. In the Arabic ink function the horizontal coordinate increases leftward, and height increases upward. Each slash starts a line endpoint or a cubic control pair and endpoint. Both joins stay at height zero.

```sh
python -m pip install -r requirements-dev.txt cairosvg
python build.py
python specimen.py
python -m pytest -q
```

Browser parity tests use Node.js. Inkscape tests require Inkscape and its Python dependencies in the test interpreter. The PNG specimen requires Cairo.

## Origins and licences

Derived from [Masar](https://github.com/iret33/masar-arabic-plotter-font). Nada replaces the Arabic letter drawings and adapts the dot treatment, editor, font builds and extension. It retains Masar's shaping and layout engines, figures, punctuation, diacritics and test infrastructure.

Font drawings and fonts are under [SIL OFL 1.1](OFL.txt), code under [MIT](LICENSE-CODE.txt), and the Inkscape extension under [GPL 2 or later](inkscape/COPYING.txt).
