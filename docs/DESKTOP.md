# Using Raugen Color

[Install and launch](../README.md#run-locally) · [Screenshot gallery](ui/README.md) · [Python API](LIBRARY.md)

## Check a text and background pair

1. Under **Create**, open **Color Palette Viewer** from the left panel.
2. Paste `#182338 #F7FAFF #386EDC` and choose **Preview colors**.
3. Open **Contrast**. The first color is the text, the second is its background. Check the normal and large text results separately.
4. Select the first swatch, edit **HEX value** and press Tab to compare another shade. Choose **Save palette** to keep it locally or **Export CSS** to use the values in a project.

![A five-color palette with the third swatch selected for editing](ui/studio.png)

## Navigate the workspace

Use **File** for opening and exporting work, **Edit** for changes and **View** for panel visibility and full screen. **Help** opens the studio information. Press **Escape** to dismiss an open menu.

The tabs above the toolbar group commands by task. Use **View → Hide side panels** for more space and **View → Show side panels** to restore them. The studio starts in dark mode. The theme button in the header switches between light and dark and remembers your choice when browser storage is available.

The six tabs group 16 tools. Choose a tool on the left, inspect the preview in the center and edit the selected swatch on the right. The status bar shows the current tool and number of swatches.

## Start from a color

**Explore** includes searchable colors, palettes and gradients. Choose an entry to apply it. Under **Create**, use **Color Wheel** or **Palette generator** to set a harmony and adjust **Base hue**. This control derives its hue from the first swatch even when you select another swatch for editing.

Choose **Add color** to duplicate the selected value, edit it, then use **Move left** or **Move right** to set the order. **Remove** deletes the selection. Save a version before shuffling, generating another harmony or changing tools that rebuild the palette.

## Pick or extract colors from a photo

1. Click **Open photo** and choose a local image. Under **Extract**, open **Image Color Picker**. Click the photo and read the sampled hex value.
2. Choose **Extract palette**, set the count and click **Extract palette**. Inspect the result for similar shades.
3. To share a visual reference, use **Photo collage**. Choose **Bottom** or **Right** for the strip, then **Export PNG**.

## Create a gradient

Use **Gradients → Color Gradient** to preview a continuous blend. Adjust **Angle** or enable **Radial**. To get discrete colors, choose **Gradient Palette** and set **Steps**. The intermediate swatches are recalculated from the endpoints. Edit those endpoints to change the ramp.

## Read the results

**Contrast** tests only swatches one and two. Move another color into one of those positions to check it. The result applies to that pair of solid colors. Review the actual design separately when it includes transparency, imagery or gradients.

In **Convert**, choose the tool for HEX, RGB, HSV or CMYK and enter the values for the selected color. Review the nearest reference colors alongside their codes.

## Review all swatch pairs

Choose **Contrast CSV** on the toolbar or **Export → Contrast report**. Open `contrast.csv` in a spreadsheet. A five-swatch palette has ten pairs. Filter the `normal_aa` column to `True` to shortlist text and background combinations, then use the swatch numbers to find them on the canvas.

Each pair appears once, sorted by decreasing contrast. Equal hex values in different positions are kept. The checks use the full ratio before display rounding.

## Save or share

**Save palette** stores up to 24 recent palettes in `~/.config/raugen-color/palettes.json` under your home directory. Select a saved row to reload it. Save an exported copy for long-term use. The saved swatches do not include the original photo.

Use **Copy colors** for a quick transfer. Choose **Export → CSS stylesheet** for variables and a gradient, **Tailwind colors** for an `@theme` block, or **JSON palette** for ordered values. SVG is a swatch strip. PNG reflects the active output, so switch to the collage or gradient tool first when that is what you want to share.

## Files and limits

| Task | Accepted input or result |
| --- | --- |
| Paste a palette | 2–12 colors in three- or six-digit hex |
| Open a photo | PNG, JPG, JPEG, WebP, GIF, BMP, TIF, TIFF |
| Export report | CSV of all swatch pairs and contrast results |
| Export values | CSS custom properties, Tailwind theme variables, JSON array of hex strings |
| Export artwork | SVG swatches or a PNG of the palette, gradient or collage |

Photo uploads have an 80 MB request limit including overhead. Pantone results are approximate matches from a curated list. Use a physical reference and a color-managed proof for print decisions.

## Running a local session

Start `python3 run.py` from the checkout and leave the terminal open. If the browser does not appear, open [127.0.0.1:8773](http://127.0.0.1:8773/). To avoid a port conflict, start `python3 run.py --no-browser --port 8873` and visit [the alternate address](http://127.0.0.1:8873/). On Windows use `py -3` in place of `python3`.

Tabs connected to one server share its working session. Use separate processes on different ports for independent projects. The server can write temporary copies to disk. Do not rely on closing a tab to remove them. Look in your browser’s download history for exports. Save your work before stopping the server with **Ctrl+C**.

## Shape a gradient and compare swatches

In **Color Gradient**, click a swatch, change its percentage and press Enter. Stay between adjacent stops. Set two stops to the same percentage for a hard edge. **Space evenly** restores equal spacing. Your positions apply to CSS and gradient PNG exports. Adding, removing or replacing swatches resets spacing. Saved palettes store the colors.

The inspector shows Protan, Deutan and Tritan approximations of the current swatches. Click a preview swatch to edit the original. Compare adjacent colors and use the contrast report separately. The previews use the [Machado, Oliveira and Fernandes model](https://profs.ic.uff.br/~laffernandes/content/publications/journal/2009_tvcg_15%286%29/machado_oliveira_fernandes-tvcg-15%286%29-2009-corrected.pdf).

![Shape a gradient and compare swatches](ui/stops.png)
