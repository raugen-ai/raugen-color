"""Working palette, tools, and saved palettes."""

from __future__ import annotations

import json
from pathlib import Path

from raugen_color.colors import HARMONIES, harmonize, hex_color, ink, steps

TOOLS = [
    {
        "id": "popular-colors",
        "group": "Explore",
        "title": "Popular Colors",
        "description": "Browse colors by name and add individual swatches to a palette.",
    },
    {
        "id": "popular-color-palettes",
        "group": "Explore",
        "title": "Popular Color Palettes",
        "description": "Filter curated color combinations by theme and make a copy your own.",
    },
    {
        "id": "popular-color-gradient",
        "group": "Explore",
        "title": "Popular Color Gradients",
        "description": "Browse ready-made blends and copy their CSS for a background.",
    },
    {
        "id": "color-wheel",
        "group": "Create",
        "title": "Color Wheel",
        "description": "Pick a hue on the wheel and compare complementary, analogous and triadic colors.",
    },
    {
        "id": "color-palette-generator",
        "group": "Create",
        "title": "Color Palette Generator",
        "description": "Start with a base color, choose a harmony and refine each swatch.",
    },
    {
        "id": "palette-viewer",
        "group": "Create",
        "title": "Color Palette Viewer",
        "description": "Paste a set of hex colors to preview a design, reorder the swatches and export the palette.",
    },
    {
        "id": "color-gradient-maker",
        "group": "Gradients",
        "title": "Color Gradient Maker",
        "description": "Blend multiple colors, adjust the direction and copy a CSS gradient.",
    },
    {
        "id": "color-gradient-palette-maker",
        "group": "Gradients",
        "title": "Gradient Palette Maker",
        "description": "Choose two endpoints and turn a smooth transition into evenly spaced color steps.",
    },
    {
        "id": "image-color-picker",
        "group": "Extract",
        "title": "Image Color Picker",
        "description": "Select a pixel in a photo to read its HEX, RGB and HSV values.",
    },
    {
        "id": "image-color-palette-extractor",
        "group": "Extract",
        "title": "Image Color Palette Extractor",
        "description": "Find dominant colors in a photo and edit the resulting palette.",
    },
    {
        "id": "palette-collage-maker",
        "group": "Extract",
        "title": "Palette Collage Maker",
        "description": "Pair a photo with its color swatches and download the composition as a PNG.",
    },
    {
        "id": "color-contrast-checker",
        "group": "Contrast",
        "title": "Color Contrast Checker",
        "description": "Compare foreground and background colors with a live text sample and WCAG contrast ratios.",
    },
    {
        "id": "hex-to-pantone-converter",
        "group": "Convert",
        "title": "HEX to Pantone Converter",
        "description": "Compare a web color with nearby shades in a curated Pantone reference list.",
    },
    {
        "id": "rgb-to-pantone-converter",
        "group": "Convert",
        "title": "RGB to Pantone Converter",
        "description": "Enter red, green and blue values to find similar Pantone swatches for a print proof.",
    },
    {
        "id": "hsv-to-pantone-converter",
        "group": "Convert",
        "title": "HSV to Pantone Converter",
        "description": "Adjust hue, saturation and value and compare approximate Pantone matches.",
    },
    {
        "id": "cmyk-to-pantone-converter",
        "group": "Convert",
        "title": "CMYK to Pantone Converter",
        "description": "Preview process ink percentages on screen and look up nearby Pantone references.",
    },
]

TOOL_BY_ID = {tool["id"]: tool for tool in TOOLS}
DEFAULT_TOOL = "color-palette-generator"
INITIAL = ["#493DAC", "#8974FD", "#E6DFFF", "#FF885F", "#FFCFA1"]
MIN_SWATCHES = 2
MAX_SWATCHES = 12
MAX_SAVED = 24


class StudioError(ValueError):
    """A recoverable studio error shown to the user."""


def tool(tool_id: str | None) -> dict:
    return TOOL_BY_ID.get(tool_id or "", TOOL_BY_ID[DEFAULT_TOOL])


def first_palette(tool_id: str) -> list[str]:
    if tool_id == "color-contrast-checker":
        return ["#31265A", "#F5E7D1"]
    if tool_id == "color-gradient-palette-maker":
        return steps("#360C61", "#FFAB67", 6)
    if tool_id == "color-wheel":
        return harmonize("#CD4A6B", "Analogous")
    if "pantone" in tool_id:
        if tool_id.startswith("hex"):
            base = "#9B50B1"
        elif tool_id.startswith("hsv"):
            base = "#BC2947"
        elif tool_id.startswith("rgb"):
            base = "#2058BF"
        else:
            base = "#F4CB24"
        return [base, "#FFFFFF"]
    if tool_id == "image-color-picker":
        return ["#217C86", "#F68539", "#A8D0B3", "#FFE6B3"]
    if tool_id == "palette-collage-maker":
        return ["#A7C6EC", "#B87768", "#D7B18D", "#372617", "#694737"]
    if tool_id == "image-color-palette-extractor":
        return ["#2988D9", "#192605", "#666937", "#D8C6B9", "#78AADA"]
    return list(INITIAL)


def parse_palette_text(text: str) -> list[str]:
    parts = [part for part in text.replace(";", " ").replace(",", " ").split() if part]
    colors = [hex_color(part) for part in parts]
    if len(colors) < MIN_SWATCHES or len(colors) > MAX_SWATCHES or any(color is None for color in colors):
        raise StudioError("Enter 2–12 hex colors separated by commas or spaces.")
    return [color for color in colors if color]


def valid_saved(row: object) -> bool:
    return (
        isinstance(row, list)
        and MIN_SWATCHES <= len(row) <= MAX_SWATCHES
        and all(isinstance(color, str) and hex_color(color) == color for color in row)
    )


def load_saved(path: Path) -> list[list[str]]:
    if not path.exists():
        return []
    try:
        entries = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(entries, list):
        return []
    return [list(row) for row in entries if valid_saved(row)][:MAX_SAVED]


def save_saved(path: Path, palettes: list[list[str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(palettes[:MAX_SAVED], indent=2) + "\n", encoding="utf-8")


def remember(saved: list[list[str]], colors: list[str]) -> list[list[str]]:
    key = ",".join(colors)
    kept = [row for row in saved if ",".join(row) != key]
    return [list(colors), *kept][:MAX_SAVED]


class Palette:
    def __init__(self, tool_id: str = DEFAULT_TOOL) -> None:
        self.tool_id = tool_id if tool_id in TOOL_BY_ID else DEFAULT_TOOL
        self.colors = first_palette(self.tool_id)
        self.focus = 0
        self.mode = "Analogous"
        self.angle = 115
        self.stops: list[float] | None = None
        self.radial = False
        self.amount = 5
        self.position = "Bottom"

    @property
    def ramp(self) -> bool:
        return self.tool_id == "color-gradient-palette-maker"

    @property
    def gradient(self) -> bool:
        return self.tool_id in {"popular-color-gradient", "color-gradient-maker"}

    @property
    def photo_tool(self) -> bool:
        return tool(self.tool_id)["group"] == "Extract"

    @property
    def convert(self) -> bool:
        return tool(self.tool_id)["group"] == "Convert"

    def css(self) -> str:
        kind = "radial-gradient(circle, " if self.radial else f"linear-gradient({self.angle}deg, "
        values = self.colors if self.stops is None else [
            f"{color} {stop:g}%" for color, stop in zip(self.colors, self.stops)
        ]
        return kind + ", ".join(values) + ")"

    def positions(self) -> list[float]:
        if self.stops is not None:
            return self.stops.copy()
        return [100*i/(len(self.colors)-1) for i in range(len(self.colors))]

    def select_tool(self, tool_id: str) -> None:
        self.tool_id = tool(tool_id)["id"]
        self.focus = 0
        if self.ramp:
            self.colors = steps(self.colors[0], self.colors[-1], len(self.colors))
        if self.tool_id == "popular-color-gradient":
            self.radial = False

    def replace(self, colors: list[str]) -> None:
        parsed = []
        for color in colors:
            value = hex_color(color)
            if value is None:
                raise StudioError(f"Invalid color: {color}")
            parsed.append(value)
        if not MIN_SWATCHES <= len(parsed) <= MAX_SWATCHES:
            raise StudioError("A palette needs 2 to 12 colors.")
        self.stops = None
        self.colors = steps(parsed[0], parsed[-1], len(parsed)) if self.ramp else parsed
        self.focus = 0

    def edit(self, index: int, color: str) -> None:
        value = hex_color(color)
        if value is None:
            raise StudioError("Use three or six hex digits.")
        if not 0 <= index < len(self.colors):
            raise StudioError("That swatch is not in the palette.")
        next_colors = list(self.colors)
        next_colors[index] = value
        self.colors = steps(next_colors[0], next_colors[-1], len(next_colors)) if self.ramp else next_colors
        self.focus = index

    def add(self) -> None:
        if self.ramp:
            raise StudioError("Gradient steps are set with the step control.")
        if len(self.colors) >= MAX_SWATCHES:
            raise StudioError("A palette can hold 12 colors.")
        self.stops = None
        self.colors.append(self.colors[self.focus])
        self.focus = len(self.colors) - 1

    def remove(self, index: int) -> None:
        if self.ramp:
            raise StudioError("Gradient steps are set with the step control.")
        if len(self.colors) <= MIN_SWATCHES:
            raise StudioError("A palette needs at least two colors.")
        self.stops = None
        self.colors = [color for i, color in enumerate(self.colors) if i != index]
        self.focus = min(self.focus, len(self.colors) - 1)

    def move(self, index: int, offset: int) -> None:
        target = index + offset
        if not 0 <= index < len(self.colors) or not 0 <= target < len(self.colors):
            return
        self.colors[index], self.colors[target] = self.colors[target], self.colors[index]
        if self.ramp:
            self.colors = steps(self.colors[0], self.colors[-1], len(self.colors))
        self.focus = target

    def shuffle(self, order: list[int] | None = None) -> None:
        if order is None:
            import random

            order = list(range(len(self.colors)))
            random.shuffle(order)
        self.replace([self.colors[i] for i in order])

    def generate(self, base: str | None = None) -> None:
        color = hex_color(base) if base else self.colors[0]
        if color is None:
            raise StudioError("Use three or six hex digits.")
        self.replace(harmonize(color, self.mode))

    def set_steps(self, count: int) -> None:
        self.stops = None
        self.colors = steps(self.colors[0], self.colors[-1], count)
        self.focus = 0

    def reset(self) -> None:
        self.stops = None
        self.colors = first_palette(self.tool_id)
        self.focus = 0

    def apply_extracted(self, found: list[str]) -> None:
        if not found:
            raise StudioError("No opaque colors found.")
        self.replace(found if len(found) > 1 else [found[0], ink(found[0])])
