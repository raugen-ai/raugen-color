"""raugen-color desktop studio and color library.

Importing this package does not start the desktop window.
"""

from raugen_color.colors import (
    HARMONIES,
    cmyk,
    contrast,
    distance,
    dominant,
    from_cmyk,
    from_hsv,
    harmonize,
    hex_color,
    hsv,
    ink,
    luminance,
    rgb,
    steps,
    to_hex,
    wcag,
)
from raugen_color.engine import (
    Engine,
    export_palette,
    export_png,
    extract,
    open_photo,
    palette_text,
    render_collage,
    render_gradient,
    render_palette,
    sample,
)
from raugen_color.library import (
    GRADIENTS,
    NAMED_COLORS,
    PALETTES,
    PANTONE,
    nearest_pantone,
    search_gradients,
    search_named,
    search_palettes,
)
from raugen_color.model import Palette, StudioError, parse_palette_text

__version__ = "0.1.0"

__all__ = [
    "Engine",
    "GRADIENTS",
    "HARMONIES",
    "NAMED_COLORS",
    "PALETTES",
    "PANTONE",
    "Palette",
    "StudioError",
    "cmyk",
    "contrast",
    "distance",
    "dominant",
    "export_palette",
    "export_png",
    "extract",
    "from_cmyk",
    "from_hsv",
    "harmonize",
    "hex_color",
    "hsv",
    "ink",
    "luminance",
    "nearest_pantone",
    "open_photo",
    "palette_text",
    "parse_palette_text",
    "render_collage",
    "render_gradient",
    "render_palette",
    "rgb",
    "sample",
    "search_gradients",
    "search_named",
    "search_palettes",
    "steps",
    "to_hex",
    "wcag",
]
