# Raugen Color

**Create palettes, sample photos, and check contrast before exporting design tokens.**

Build a palette from a photograph, a single hue or a list of hex values. Check foreground and background contrast, then export the same swatches as CSS variables, a Tailwind theme or a visual reference.

[Studio guide](docs/DESKTOP.md) · [Python API](docs/LIBRARY.md) · [Screenshots](docs/ui/README.md) · [Build a desktop package](packaging/README.md)

![A five-color palette with the third swatch selected for editing](docs/ui/studio.png)

## Check a text and background pair

1. Under **Create**, open **Color Palette Viewer** from the left panel.
2. Paste `#182338 #F7FAFF #386EDC` and choose **Preview colors**.
3. Open **Contrast**. The first color is the text, the second is its background. Check the normal and large text results separately.
4. Select the first swatch, edit **HEX value** and press Tab to compare another shade. Choose **Save palette** to keep it locally or **Export CSS** to use the values in a project.

Choose **Contrast CSV** to compare every pair in a palette. The spreadsheet starts with the highest contrast and lists the swatch numbers, hex values, ratio and AA and AAA results for normal and large text.

## Shape a gradient and compare swatches

Choose **Gradients** and set each swatch’s stop position. Compare the palette in three color vision previews while keeping its original hex values.

## Run locally

Use [Python 3.11 or later](https://www.python.org/downloads/), Git and a current browser on Windows, macOS or Linux. The studio includes a sample photo and a built-in color library, so you can explore without importing a file.

```bash
git clone https://github.com/raugen-ai/raugen-color.git
cd raugen-color
python3 run.py
```

On Windows, use `py -3 run.py` for the last command or double-click `run.bat`. On macOS you can also open `run.command`.

The launcher creates `.venv` and installs missing dependencies on first use. Allow network access for setup. It opens [127.0.0.1:8773](http://127.0.0.1:8773/) and serves the bundled interface from your computer. Keep the terminal open while you work. Export your files before stopping the server with **Ctrl+C**.

## Files and formats

| Task | Accepted input or result |
| --- | --- |
| Paste a palette | 2–12 colors in three- or six-digit hex |
| Open a photo | PNG, JPG, JPEG, WebP, GIF, BMP, TIF, TIFF |
| Export report | CSV of all swatch pairs and contrast results |
| Export values | CSS custom properties, Tailwind theme variables, JSON array of hex strings |
| Export artwork | SVG swatches or a PNG of the palette, gradient or collage |

Photo uploads have an 80 MB request limit including overhead. Pantone results are approximate matches from a curated list. Use a physical reference and a color-managed proof for print decisions.

## Use the Python library

Generate a harmony from a blue base and write a stylesheet. The exported CSS exposes numbered swatches such as `--color-swatch-1` and a `--gradient` property.

```python
from raugen_color import Engine

palette = Engine()
palette.generate("#3366FF")
palette.export_palette("palette.css", "CSS")
```

See the [library guide](docs/LIBRARY.md) for installation, additional examples and the API reference.

## Develop and test

From the repository root, run `make test` on macOS or Linux. With an activated Python environment on any platform, use the following commands.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

The [React interface](studio/app) runs on Next.js. To work on it, install Node.js 22.13 or later and use npm from the repository root.

```bash
npm ci --prefix studio
npm run typecheck --prefix studio
npm run build --prefix studio
```

For live editing, keep `python3 run.py --no-browser` running and start `npm run dev --prefix studio` in a second terminal. The [development server](http://127.0.0.1:3013/) forwards API calls to port 8773. The production build replaces [raugen_color/web](raugen_color/web) with the static interface. Test that build through `run.py` and commit the generated assets with the source changes.

[All documentation](docs/README.md) · [Apache 2.0 license](LICENSE) · Online studio · [Color Studio](https://raugen.com/ai-studio/color-studio)
