# raugen-color

raugen-color is a local color studio for Windows, macOS, and Linux. Browse named colors, palettes, and gradients, build harmonies, extract colors from a photo, check contrast, compare approximate Pantone references, and export CSS, Tailwind, JSON, SVG, or PNG. The studio opens in your browser and keeps photos and palettes on this device. The same package can also be imported from another Python program.

The online color studio is [Color Studio](https://raugen.com/ai-studio/color-studio) on raugen.com.

![raugen-color with the tool list, a working palette, and the palette generator](docs/ui/studio.png)

## Get the studio

Run raugen-color from source, or build a desktop package with the [packaging guide](packaging/README.md). A packaged build includes Python, so it opens without a separate Python install. Running from source opens the local studio in your browser. Photos and palettes stay on this device.

## Features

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

See the [user guide](docs/DESKTOP.md) for the workspace and step-by-step tasks.

Pantone matches are approximate screen comparisons against a curated reference list. Check a physical color guide before printing.

## Supported files

| Kind | Formats |
| --- | --- |
| Photos | `.png` `.jpg` `.jpeg` `.webp` `.gif` `.bmp` `.tif` `.tiff` |
| Palette export | `.css` `.json` `.svg` |
| Image export | `.png` |

## Requirements

- Windows, macOS, or Linux
- Python 3.11 or later, when running from source or using the library
- A browser, when running the studio from source
- No separate Python install for a packaged desktop build

## Run from source

```bash
git clone https://github.com/raugen-ai/raugen-color.git
cd raugen-color
make run
```

`make run` creates `.venv` if needed, installs the package, and opens the studio at [http://127.0.0.1:8773/](http://127.0.0.1:8773/). Use `make run ARGS=--no-browser` on a headless host, or `make run PORT=8873` for another port. `make test` runs the test suite. `make package` builds the desktop package for the current system.

On Windows without Make:

```powershell
git clone https://github.com/raugen-ai/raugen-color.git
cd raugen-color
py -3 -m venv .venv
.venv\Scripts\pip install -e .
.venv\Scripts\python.exe -m raugen_color
```

## Use from Python

Install the package in the environment that will import it:

```bash
pip install git+https://github.com/raugen-ai/raugen-color.git
```

The import name is `raugen_color`. Importing the library does not start the studio.

```python
from raugen_color import Engine

color = Engine()
color.generate("#3366FF")
color.export_palette("palette.css", "CSS")
print(color.colors)
```

The [library guide](docs/LIBRARY.md) lists the engine and every public function, including photo sampling, palette export, and Pantone search.

## Build a desktop package

The [packaging guide](packaging/README.md) builds `raugen-color.exe`, `raugen-color-linux`, and the two Mac disk images. Each package includes the studio and Python.

## Documentation

- [Documentation index](docs/README.md) — all raugen-color documents
- [User guide](docs/DESKTOP.md) — workspace, tools, photos, contrast, and export
- [Python library](docs/LIBRARY.md) — install, examples, and the public API
- [Screenshots](docs/ui/README.md) — sample view of the studio
- [Packaging](packaging/README.md) — build the Windows, macOS, and Linux packages

## License

Apache-2.0. See [LICENSE](LICENSE).
