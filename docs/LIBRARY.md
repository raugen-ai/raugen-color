# Raugen Color for Python

Use `raugen_color` to run the same engine from a script without opening a browser. Install with Git and Python 3.11 or later in an activated virtual environment.

```bash
python -m pip install git+https://github.com/raugen-ai/raugen-color.git
```

For a checkout, use `python -m pip install -e .` in the repository root instead. Run the examples from a writable directory. Use distinct output names to preserve your originals.

## Check a color pair and export tokens

```python
from raugen_color import Engine, contrast, wcag

palette = Engine()
palette.replace(["#182338", "#F7FAFF", "#386EDC"])
score = contrast(*palette.colors[:2])
print(round(score, 2), wcag(score))
palette.export_palette("theme.css", "Tailwind")
palette.export_palette("colors.json", "JSON")
print(palette.contrast_report()[0])
palette.export_contrast("contrast.csv")
```

Pass the unrounded ratio to `wcag` so rounding cannot change a borderline result. The Tailwind file contains an `@theme` block. JSON preserves swatch order. The format names for `export_palette` are case-sensitive.

## Sample a photo and build a palette

```python
from raugen_color import Engine, sample

palette = Engine()
palette.load_photo("photo.jpg")
print(sample(palette.photo, 0.5, 0.5))
print(palette.extract_palette(5))
palette.export_png("swatches.png")
```

Sampling coordinates are fractions of the image dimensions, measured from the top left. A fully transparent pixel can return `None`. Extraction updates the current palette. Save or export an existing palette first.

## Persist palettes in a script

```python
from raugen_color import Engine

colors = Engine(saved_path="project-palettes.json")
colors.generate("#3366FF")
colors.save_palette()
print(colors.saved[0])
```

With no `saved_path`, saved entries live in memory. The saved collection is a list of palettes, while a JSON export holds one palette. Invalid edits and unsupported photo or output formats can raise `StudioError`. Validate user input with `hex_color` before replacing a palette.

`Engine.contrast_report()` returns dictionaries sorted by decreasing ratio. Each contains `swatch_a`, `color_a`, `swatch_b`, `color_b`, `ratio` and the four boolean fields returned by `wcag`. Swatches are numbered from 1. `Engine.export_contrast(path)` writes the same rows to a UTF-8 CSV with a header. It requires two or more colors.

## API reference

The table lists public imports and selected methods. See the [engine](../raugen_color/engine.py) for implementation details and [tests](../tests) for more examples.

| Name | What it does |
| --- | --- |
| `Engine` | Central color engine. Owns the working palette, photo, and saved palettes |
| `hex_color(value)` | Return a normalized `#RRGGBB` color, or `None` if the value is not hex |
| `rgb(color)` | Return `[r, g, b]` for a hex color |
| `to_hex(values)` | Return a hex color from RGB values |
| `hsv(color)` | Return `[hue, saturation, value]` |
| `from_hsv(h, s, v)` | Return a hex color from HSV values |
| `cmyk(color)` | Return `[c, m, y, k]` |
| `from_cmyk(values)` | Return a hex color from CMYK values |
| `luminance(color)` | Return relative luminance |
| `contrast(a, b)` | Return the WCAG contrast ratio of two colors |
| `wcag(score)` | Return which WCAG levels a contrast score meets |
| `ink(background)` | Return black or white text for a background color |
| `steps(start, end, count)` | Return evenly spaced colors between two endpoints |
| `harmonize(base, mode)` | Return a harmony palette. Modes are the keys of `HARMONIES` |
| `HARMONIES` | Harmony names and hue offsets |
| `distance(a, b)` | Return the color distance used for nearest-color search |
| `dominant(pixels, count)` | Return dominant colors from RGBA pixel bytes |
| `open_photo(path)` | Open a photo and return a Pillow image |
| `sample(image, x, y)` | Return the hex color at a relative position from 0 to 1 |
| `extract(image, count)` | Return a palette extracted from a photo |
| `palette_text(colors, fmt, css)` | Return CSS, Tailwind, JSON, or SVG text for a palette |
| `export_palette(path, colors, fmt, css)` | Write a palette file and return the path |
| `render_palette(colors, width=1440, height=810)` | Render palette swatches |
| `render_gradient(colors, angle, radial, width, height)` | Render a linear or radial gradient |
| `render_collage(photo, colors, position)` | Render a photo with a swatch strip |
| `export_png(path, colors, ...)` | Write a palette, gradient, or collage PNG |
| `parse_palette_text(text)` | Read hex colors from pasted text |
| `Palette` | Working palette with `colors` and `css()` |
| `NAMED_COLORS`, `PALETTES`, `GRADIENTS`, `PANTONE` | Built-in color collections |
| `search_named(query="", category="")` | Search named colors |
| `search_palettes(query="", category="")` | Search palettes |
| `search_gradients(query="")` | Search gradients |
| `nearest_pantone(color, count=5)` | Return the nearest curated Pantone references |
| `StudioError` | Raised when a photo or export cannot be completed |

[Studio guide](DESKTOP.md) · [Documentation index](README.md)

## Shape a gradient and compare swatches

```python
from raugen_color import Engine

palette = Engine(tool_id="color-gradient-maker")
palette.replace(["#183352", "#117799", "#FCF5E1"])
palette.set_stops([0, 35, 100])
palette.export_palette("ramp.css", "CSS")
print(palette.vision_preview("Deutan"))
```

Use one ordered percentage per color, or `set_stops(None)` to reset. `vision_preview` accepts `Protan`, `Deutan` or `Tritan` and returns a separate list of hex values. The simulation applies [full-severity matrices](https://github.com/njsmith/colorspacious/blob/master/colorspacious/cvd.py) to linear RGB.
