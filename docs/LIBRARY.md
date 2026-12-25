# Use raugen-color from Python

Install the package, then import `raugen_color`. The distribution name is `raugen-color`. The import name uses an underscore because a hyphen is not valid in a Python module name.

```bash
pip install git+https://github.com/raugen-ai/raugen-color.git
```

From a local checkout:

```bash
make setup
```

Then import the package with `.venv/bin/python`.

Importing the package does not start the studio.

The local studio and other packages use the same `Engine`. Create one engine, edit its palette, extract colors from a photo, and export.

```python
from raugen_color import Engine

color = Engine()
color.generate("#3366FF")
color.export_palette("palette.css", "CSS")
color.load_photo("photo.jpg")
print(color.extract_palette(5))
color.export_png("palette.png")
```

Color conversion and photo helpers are also available as functions:

```python
from raugen_color import contrast, extract, harmonize, hex_color, open_photo, steps

print(hex_color("abc"))
print(harmonize("#3366FF", "Triadic"))
print(steps("#000000", "#FFFFFF", 5))
print(contrast("#111111", "#FFFFFF"))

photo = open_photo("photo.jpg")
colors = extract(photo, 5)
```

Invalid photo or export input raises `StudioError`. Invalid hex input to the search helpers raises `ValueError`.

## API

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
