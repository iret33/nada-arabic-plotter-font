# ندى · Nada

خط عربي خفيف مستوحى من الملاحظات اليومية. افتح ملف [المحرر](docs/index.html) في المتصفح، واكتب رسالتك، ثم نزّلها بصيغة SVG للرسم بالقلم.

![A morning note drawn with Nada Dash](docs/specimen.png)

Nada is an Arabic handwriting font for pen plotters. **Nada Dash** groups two dots into one curved flick and three into a small crest. **Nada Regular** keeps the dots separate, with a short pen stroke for each.

## Handwriting in 1.1

The hand rises into a word and settles at the end. In بيننا, consecutive teeth alternate in height. The ل after ا is shorter, and م, ه and ر have special forms after ل. Arabic-Indic digits, hamzas and vowel marks follow the same hand.

![Nada Dash before and after, shaped with HarfBuzz](docs/comparison.png)

The editor, CLI and Inkscape extension use the same contextual rules as OpenType’s `calt` feature. Keep contextual alternates enabled in your typography app. Plain SVG fonts and Unicode presentation forms only carry the basic positional shapes.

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

Use `--dots pen` for individual pen marks (the CLI default) or `--dots square` for the original square option.

## Development

Edit src/nada/glyphs.py. In the Arabic ink function the horizontal coordinate increases leftward, and height increases upward. Each slash starts a line endpoint or a cubic control pair and endpoint. Both joins stay at height zero.

```sh
python -m pip install -e . -r requirements-dev.txt cairosvg
python build.py
python specimen.py
python -m pytest -q
```

Browser parity tests use Node.js. Inkscape tests require Inkscape and its Python dependencies in the test interpreter. The PNG specimen requires Cairo.

## Origins and licences

Derived from [Masar](https://github.com/iret33/masar-arabic-plotter-font). Nada replaces the Arabic letter drawings and adapts the dot treatment, editor, font builds and extension. It builds on Masar's shaper, layout engine, European and Persian figures, punctuation, diacritics and test infrastructure.

Font drawings and fonts are under [SIL OFL 1.1](OFL.txt), code under [MIT](LICENSE-CODE.txt), and the Inkscape extension under [GPL 2 or later](inkscape/COPYING.txt).
