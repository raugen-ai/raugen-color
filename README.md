# raugen-color

raugen-color is a desktop color studio for Windows, macOS, and Linux. Browse named colors, palettes, and gradients, build harmonies, extract colors from a photo, check contrast, compare approximate Pantone references, and export CSS, Tailwind, JSON, SVG, or PNG.

The online color studio is [Color Studio](https://raugen.com/ai-studio/color-studio) on raugen.com.

![raugen-color with the tool list, a working palette, and the palette generator](docs/ui/studio.png)

## What you can do

- Browse popular colors, palettes, and gradients
- Pick a hue on the color wheel and generate harmony palettes
- Paste hex colors to preview, reorder, and export a palette
- Blend colors into a linear or radial gradient
- Turn two endpoints into evenly spaced gradient steps
- Sample a pixel in a photo and read HEX, RGB, HSV, and CMYK
- Extract a palette from a photo and make a swatch collage
- Check WCAG contrast for normal and large text
- Compare HEX, RGB, HSV, or CMYK with a curated Pantone reference list
- Save the latest 24 palettes on this device
- Export CSS variables, Tailwind tokens, JSON, SVG swatches, or a PNG

See the [user guide](docs/DESKTOP.md) for the workspace, menus, and step-by-step tasks.

Pantone matches are approximate screen comparisons against a curated reference list. Check a physical color guide before printing. Photos stay on this device.

## Supported files

| Kind | Formats |
| --- | --- |
| Photos | `.png` `.jpg` `.jpeg` `.webp` `.gif` `.bmp` `.tif` `.tiff` |
| Palette export | `.css` `.json` `.svg` |
| Image export | `.png` |

## Documentation

- [Documentation index](docs/README.md) — all raugen-color documents
- [User guide](docs/DESKTOP.md) — workspace, tools, photos, contrast, and export
- [Screenshots](docs/ui/README.md) — sample view of the studio
- [Packaging](packaging/README.md) — build the Windows, macOS, and Linux packages
- [Python library](docs/LIBRARY.md) — call the studio from another Python package

## Install from source

Python 3.11 or later is required.

```bash
git clone https://github.com/raugen-ai/raugen-color.git
cd raugen-color
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -e .
.venv/bin/python -m raugen_color
```

On Linux and macOS, `make install` and `make run` do the same from the repository root.

Other Python packages can import the installed library. See [Use raugen-color from Python](docs/LIBRARY.md).

```python
from raugen_color import contrast, harmonize

print(harmonize("#3366FF", "Triadic"))
print(contrast("#111111", "#FFFFFF"))
```

On Windows, use `.venv\Scripts\python.exe -m raugen_color`.

## License

Apache-2.0. See [LICENSE](LICENSE).
