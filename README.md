# W8W Mandala Algorithm

Reference implementation of the W8W mandala algorithm by Isaac Moraga
([withinthevacuum.com](https://withinthevacuum.com)).

> From the void a pulse of potential emerges. Through movement and rotation,
> complex patterns arise. A seed holds the potential of a tree that does not yet exist.

## How it works

1. **Input**: a block of text, a drawing, or an image (dark strokes on a light background).
2. **Clean**: near-white pixels become transparent (`--threshold`, default 220).
3. **Rotate**: the whole block (not line by line) is copied N times around a common
   center. N is random between 8 and 36 unless `--copies` is set, with a small random
   angle wobble and a tiny offset for an organic feel.
4. **Mirror**: every odd copy is flipped for bilateral symmetry.
5. **Fit**: the block is scaled so its half-diagonal fits inside the canvas, so no
   rotation can ever be clipped.

## Contents

| Path | What it is |
|------|------------|
| `mandala.py` | Python implementation (Pillow + NumPy), command line |
| `web/mandala-generator.html` | Browser version (JavaScript / Canvas), the one running on the website |
| `examples/` | Sample input and outputs |

## Python usage

```bash
pip install -r requirements.txt

python mandala.py examples/input.jpg -o mandala.png
python mandala.py examples/input.jpg --copies 24 --seed 42 --style site
python mandala.py examples/input.jpg --background white --size 3000
```

| Option | Default | Meaning |
|--------|---------|---------|
| `-o, --output` | `mandala.png` | Output file |
| `--size` | `1200` | Square output size in px |
| `--copies` | random | Fixed number of copies |
| `--min-copies / --max-copies` | `8 / 36` | Range for the random count |
| `--threshold` | `220` | Brightness above which pixels become transparent |
| `--seed` | random | Reproducible results |
| `--style` | `plain` | `site` applies the green/amber palette from the website |
| `--background` | `dark` | `dark`, `white` or `transparent` |

## Web version

Open `web/mandala-generator.html` in a browser. It has three modes (text, image,
drawing) and runs entirely client side. Note: the page includes the site's
Netlify forms and links; strip them if you reuse it elsewhere.

## License

[Mozilla Public License 2.0](LICENSE). In short: you can use, modify and build
commercial products with this code. If you modify the MPL-licensed files and
distribute them, those changes must be shared under the same license. Larger works
that merely use it can stay under their own license. Images generated with the
tool belong to whoever made them.

The name "withinthevacuum", the logo, and the site's photos and copy are not
covered by this license.
