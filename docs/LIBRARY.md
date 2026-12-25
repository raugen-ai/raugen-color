# Use raugen-color from Python

Install the package, then import `raugen_color`. The distribution name is `raugen-color`. The import name uses an underscore because a hyphen is not valid in a Python module name.

```bash
pip install git+https://github.com/raugen-ai/raugen-color.git
```

From a local checkout:

```bash
pip install -e .
```

Importing the package does not open the desktop window.

```python
from raugen_color import contrast, harmonize, hex_color, steps

print(hex_color("abc"))
print(harmonize("#3366FF", "Triadic"))
print(steps("#000000", "#FFFFFF", 5))
print(contrast("#111111", "#FFFFFF"))
```

Read a photo and extract a palette:

```python
from raugen_color import extract, open_photo, render_palette

photo = open_photo("photo.jpg")
colors = extract(photo, 5)
render_palette(colors).save("palette.png")
```

Other calls include `rgb`, `hsv`, `cmyk`, `sample`, `nearest_pantone`, `search_palettes`, and `export_palette`. Invalid photo or export input raises `StudioError`.
