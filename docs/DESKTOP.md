# raugen-color user guide

This guide describes the raugen-color workspace and the tasks you can complete in the studio.

![raugen-color with the tool list, preview, and working palette](ui/studio.png)

## Workspace

The window has four areas:

| Area | Purpose |
| --- | --- |
| Menu bar | File, Edit, Tools, and Help |
| Toolbar | Open photo, save, copy, shuffle, export PNG, and the tool list |
| Tools | The 16 color tools and the controls for the current tool |
| Preview | The wheel, gradient, photo, collection, contrast sample, or Pantone matches |
| Working palette | Swatches, export buttons, and palettes saved on this device |

The status bar shows the current tool, the number of swatches, and the contrast of the first pair.

## Choose a tool

1. Click a tool in the **Tools** list, choose it on the toolbar, or open **Tools** in the menu.
2. Use the controls under the tool description.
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

- Enter a hex code, or click **Pick color**.
- On the color wheel or palette generator, choose a harmony and move the hue slider, or click **Generate palette**.
- Click the wheel to set hue and saturation.
- In the palette viewer, paste 2 to 12 hex colors and click **Preview colors**.
- Select a swatch, then choose a named color to replace it. Choosing a palette or gradient replaces the working palette.
- Add, reorder, or remove swatches. A palette holds 2 to 12 colors.
- **Edit → Shuffle** reorders the swatches. **Edit → Reset palette** restores the starting colors for the current tool.

## Work with a photo

1. Choose Image Color Picker, Image Color Palette Extractor, or Palette Collage Maker.
2. Click **Open photo**, **File → Open photo…**, or drop an image on the window.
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
- Click a saved palette to restore it. **Delete saved palette** removes the selected one.
- **Copy** copies the working palette as hex codes.
- Export CSS, Tailwind, JSON, or SVG from the working palette, or from **File → Export palette**.
- **Export PNG** saves the palette, the gradient, or the collage.

CSS export writes `:root` variables and a `--gradient` value. Tailwind export writes an `@theme` block.

## Shortcuts

| Keys | Action |
| --- | --- |
| Ctrl+O | Open photo |
| Ctrl+S | Save palette |
| Ctrl+C | Copy palette |
| Ctrl+E | Export PNG |

## Related documents

- [Product overview](../README.md)
- [Screenshots](ui/README.md)
- [Packaging](../packaging/README.md)
- [Python library](LIBRARY.md)
