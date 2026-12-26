# raugen-color user guide

This guide describes the raugen-color workspace and the tasks you can complete in the studio.

![raugen-color with the tool list, preview, and working palette](ui/studio.png)

## Workspace

Start the studio from the repository root. On Windows, double-click `run.bat` or run `py -3 run.py`. On macOS, double-click `run.command` or run `python3 run.py`. On Linux, run `make run` or `python3 run.py`. It opens at [http://127.0.0.1:8773/](http://127.0.0.1:8773/).

The workspace has four areas:

| Area | Purpose |
| --- | --- |
| Toolbar | Open photo, save, copy, shuffle, reset, and export PNG, CSS, Tailwind, JSON, or SVG |
| Tools | The 16 color tools |
| Preview | The library, wheel, gradient, photo, contrast sample, or Pantone matches |
| Working palette | Swatches and palettes saved on this device |

The studio opens in dark mode. Use **Light** or **Dark** in the header to switch, and the choice stays on this device.

The status bar shows the current tool and the number of swatches.

## Choose a tool

1. Click a tool in the **Tools** list.
2. Use the controls in the preview.
3. Edit the working palette on the right.

The tools are:

| Group | Tools |
| --- | --- |
| Explore | Popular Colors, Popular Color Palettes, Popular Color Gradients |
| Create | Color Wheel, Color Palette Generator, Color Palette Viewer |
| Gradients | Color Gradient Maker, Gradient Palette Maker |
| Extract | Image Color Picker, Image Color Palette Extractor, Palette Collage Maker |
| Contrast | Color Contrast Checker |
| Convert | HEX, RGB, HSV, and CMYK to Pantone Converter |

## Build a palette

- Enter a hex code for the selected swatch.
- On the color wheel or palette generator, choose a harmony, move the hue slider, or click **Generate palette**.
- In the palette viewer, paste 2 to 12 hex colors and click **Preview colors**.
- Select a swatch, then choose a named color to replace it. Choosing a palette or gradient replaces the working palette.
- Add, reorder, or remove swatches. A palette holds 2 to 12 colors.
- **Shuffle** reorders the swatches. **Reset** restores the starting colors for the current tool.

## Work with a photo

1. Choose Image Color Picker, Image Color Palette Extractor, or Palette Collage Maker.
2. Click **Open photo**, or drop an image on the preview.
3. Click the photo to sample a pixel.
4. For extraction or a collage, set how many colors to extract and click **Extract palette**.
5. For a collage, place the swatches on the bottom or the right, then export PNG.

The studio opens a sample photo until you choose your own. Photos stay on this device.

Supported photos are `.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`, `.bmp`, `.tif`, and `.tiff`.

## Check contrast

Color Contrast Checker uses the first swatch as text and the second as background. The preview shows a headline, a paragraph, the contrast ratio, and WCAG AA and AAA results for normal and large text.

Normal text passes AA at 4.5:1 and AAA at 7:1. Large text passes AA at 3:1 and AAA at 4.5:1.

## Compare Pantone references

The convert tools accept HEX, RGB, HSV, or CMYK. The preview lists the five closest colors in a curated Pantone reference list. Click a match to copy its code.

These matches are approximate screen comparisons. Check a physical color guide before printing.

## Save and export

- **Save palette** keeps the working palette on this device. The studio keeps the latest 24.
- Click a saved palette to restore it. **Delete** removes the selected one.
- **Copy** copies the working palette as hex codes.
- Export CSS, Tailwind, JSON, SVG, or PNG from the toolbar.

CSS export writes `:root` variables and a `--gradient` value. Tailwind export writes an `@theme` block.

## Related documents

- [Product overview](../README.md)
- [Screenshots](ui/README.md)
- [Packaging](../packaging/README.md)
- [Python library](LIBRARY.md)
