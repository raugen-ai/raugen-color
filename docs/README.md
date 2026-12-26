# Raugen Color documentation

Build a palette from a photograph, a single hue or a list of hex values. Check foreground and background contrast, then export the same swatches as CSS variables, a Tailwind theme or a visual reference.

| Goal | Where to start |
| --- | --- |
| Launch from a checkout | [Installation and development](../README.md#run-locally) |
| Check a text and background pair | [Studio guide](DESKTOP.md) |
| Find a control in the dark workspace | [Screenshot gallery](ui/README.md) |
| Check a color pair and export tokens | [Python examples and API](LIBRARY.md) |
| Distribute a build | [Packaging and local release checks](../packaging/README.md) |

## Before you start

The studio includes a sample photo and a built-in color library, so you can explore without importing a file. The default local address is [127.0.0.1:8773](http://127.0.0.1:8773/). The packaged interface is included in this repository.

Photo uploads have an 80 MB request limit including overhead. Pantone results are approximate matches from a curated list. Use a physical reference and a color-managed proof for print decisions.

## Where the code lives

[Studio components](../studio/app) render the workspace. The [local server](../raugen_color/server.py) handles browser requests and calls the [Python engine](../raugen_color/engine.py). See [tests](../tests) for executable examples of supported behavior.
