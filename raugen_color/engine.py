"""Photo sampling, palette extraction, and file export."""

from __future__ import annotations

import csv
from bisect import bisect_right
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

from raugen_color.colors import VISION, simulate, contrast, from_hsv, rgb, to_hex, wcag
from raugen_color.library import (
    SAMPLE_PHOTO,
    named_categories,
    nearest_pantone,
    palette_categories,
    search_gradients,
    search_named,
    search_palettes,
)
from raugen_color.model import (
    DEFAULT_TOOL,
    Palette,
    StudioError,
    load_saved,
    parse_palette_text,
    remember,
    save_saved,
)

PHOTO_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff"}


def open_photo(path: str | Path) -> Image.Image:
    source = Path(path)
    if source.suffix.lower() not in PHOTO_EXTS:
        raise StudioError("Open a PNG, JPEG, WebP, GIF, BMP, or TIFF photo.")
    try:
        image = Image.open(source)
        image.load()
    except OSError as exc:
        raise StudioError("Unable to open this image.") from exc
    return image.convert("RGBA")


def sample(image: Image.Image, x: float, y: float) -> str | None:
    width, height = image.size
    px = max(0, min(width - 1, math.floor(x * width)))
    py = max(0, min(height - 1, math.floor(y * height)))
    pixel = image.convert("RGBA").getpixel((px, py))
    if pixel[3] < 1:
        return None
    return to_hex(pixel[:3])


def extract(image: Image.Image, count: int) -> list[str]:
    from raugen_color.colors import dominant

    small = image.convert("RGBA").resize((160, 160), Image.Resampling.BILINEAR)
    return dominant(small.tobytes(), count)


def palette_text(colors: list[str], fmt: str, css: str) -> str:
    tokens = "\n".join(f"  --color-swatch-{i + 1}: {color};" for i, color in enumerate(colors))
    if fmt == "SVG":
        rects = "".join(
            f'<rect width="160" height="320" x="{160 * i}" fill="{color}"/>' for i, color in enumerate(colors)
        )
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(colors) * 160} 320">{rects}</svg>'
    if fmt == "JSON":
        return json.dumps(colors, indent=2) + "\n"
    if fmt == "Tailwind":
        return "@theme {\n" + tokens + "\n}\n"
    if fmt == "CSS":
        return ":root {\n" + tokens + "\n  --gradient: " + css + ";\n}\n"
    raise StudioError(f"Unknown export format: {fmt}")


def export_palette(path: str | Path, colors: list[str], fmt: str, css: str) -> Path:
    target = Path(path)
    target.write_text(palette_text(colors, fmt, css), encoding="utf-8")
    return target


def _lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))  # type: ignore[return-value]


def _stop_color(colors: list[str], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    if len(colors) == 1:
        return tuple(rgb(colors[0]))  # type: ignore[return-value]
    scaled = t * (len(colors) - 1)
    index = min(len(colors) - 2, int(scaled))
    local = scaled - index
    return _lerp(tuple(rgb(colors[index])), tuple(rgb(colors[index + 1])), local)  # type: ignore[arg-type]


def render_gradient(colors: list[str], angle: float, radial: bool, width: int, height: int,
                    positions: list[float] | None = None) -> Image.Image:
    stops = [rgb(color) for color in colors]
    pixels = bytearray(width * height * 3)
    if positions is None:
        positions = [100*i / max(1, len(stops)-1) for i in range(len(stops))]

    def segment(t):
        percent = t * 100
        i = bisect_right(positions, percent) - 1
        if i < 0:
            return stops[0], stops[0], 0
        if i == len(stops)-1:
            return stops[i], stops[i], 0
        return stops[i], stops[i+1], (percent - positions[i]) / (positions[i+1] - positions[i])

    if radial:
        cx, cy = width / 2, height / 2
        radius = math.hypot(width, height) / 2 or 1
        for y in range(height):
            row = y * width * 3
            for x in range(width):
                t = min(1.0, math.hypot(x - cx, y - cy) / radius)
                start, end, local = segment(t)
                offset = row + x * 3
                pixels[offset] = int(start[0] + (end[0] - start[0]) * local)
                pixels[offset + 1] = int(start[1] + (end[1] - start[1]) * local)
                pixels[offset + 2] = int(start[2] + (end[2] - start[2]) * local)
        return Image.frombytes("RGB", (width, height), bytes(pixels))
    radians = math.radians(angle)
    dx, dy = math.sin(radians), -math.cos(radians)
    length = (abs(width * dx) + abs(height * dy)) / 2 or 1
    x0, y0 = width / 2 - dx * length, height / 2 - dy * length
    x1, y1 = width / 2 + dx * length, height / 2 + dy * length
    vx, vy = x1 - x0, y1 - y0
    denom = vx * vx + vy * vy or 1
    for y in range(height):
        row = y * width * 3
        for x in range(width):
            t = max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / denom))
            start, end, local = segment(t)
            offset = row + x * 3
            pixels[offset] = int(start[0] + (end[0] - start[0]) * local)
            pixels[offset + 1] = int(start[1] + (end[1] - start[1]) * local)
            pixels[offset + 2] = int(start[2] + (end[2] - start[2]) * local)
    return Image.frombytes("RGB", (width, height), bytes(pixels))


def render_palette(colors: list[str], width: int = 1440, height: int = 810) -> Image.Image:
    image = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(image)
    for i, color in enumerate(colors):
        left = math.floor(i * width / len(colors))
        right = math.floor((i + 1) * width / len(colors))
        draw.rectangle((left, 0, right, height), fill=color)
    return image


def render_collage(photo: Image.Image, colors: list[str], position: str) -> Image.Image:
    scale = min(1.0, 2000 / max(photo.size))
    width = max(1, round(photo.size[0] * scale))
    height = max(1, round(photo.size[1] * scale))
    fitted = photo.convert("RGB").resize((width, height), Image.Resampling.LANCZOS)
    side = math.ceil(width * 0.2) if position == "Right" else 0
    bottom = math.ceil(height * 0.2) if not side else 0
    canvas = Image.new("RGB", (width + side, height + bottom), "#000000")
    canvas.paste(fitted, (0, 0))
    draw = ImageDraw.Draw(canvas)
    for i, color in enumerate(colors):
        if side:
            top = math.floor(i * height / len(colors))
            draw.rectangle((width, top, width + side, math.ceil((i + 1) * height / len(colors))), fill=color)
        else:
            left = math.floor(i * width / len(colors))
            draw.rectangle((left, height, math.ceil((i + 1) * width / len(colors)), height + bottom), fill=color)
    return canvas


def export_png(
    path: str | Path,
    colors: list[str],
    *,
    angle: float = 115,
    gradient: bool = False,
    positions: list[float] | None = None,
    radial: bool = False,
    photo: Image.Image | None = None,
    position: str = "Bottom",
) -> Path:
    target = Path(path)
    if photo is not None:
        image = render_collage(photo, colors, position)
    elif gradient:
        image = render_gradient(colors, angle, radial, 1440, 810, positions)
    else:
        image = render_palette(colors)
    image.save(target, format="PNG")
    return target


class Engine:
    """Central color engine used by the local studio and other packages."""

    def __init__(self, saved_path: str | Path | None = None, tool_id: str = DEFAULT_TOOL) -> None:
        self.palette = Palette(tool_id)
        self.photo = open_photo(SAMPLE_PHOTO)
        self.photo_path = SAMPLE_PHOTO
        self.saved_path = Path(saved_path) if saved_path is not None else None
        self.saved = load_saved(self.saved_path) if self.saved_path is not None else []

    @property
    def colors(self) -> list[str]:
        return self.palette.colors

    def select_tool(self, tool_id: str) -> None:
        self.palette.select_tool(tool_id)
        if self.palette.photo_tool and self.photo is None:
            self.load_photo(SAMPLE_PHOTO)
        if tool_id in {"image-color-palette-extractor", "palette-collage-maker"}:
            try:
                self.extract_palette()
            except StudioError:
                pass

    def edit(self, index: int, color: str) -> None:
        self.palette.edit(index, color)

    def replace(self, colors: list[str]) -> None:
        self.palette.replace(colors)

    def replace_text(self, text: str) -> None:
        self.palette.replace(parse_palette_text(text))

    def add(self) -> None:
        self.palette.add()

    def remove(self, index: int | None = None) -> None:
        self.palette.remove(self.palette.focus if index is None else index)

    def move(self, offset: int, index: int | None = None) -> None:
        self.palette.move(self.palette.focus if index is None else index, offset)

    def shuffle(self) -> None:
        self.palette.shuffle()

    def reset(self) -> None:
        self.palette.reset()

    def generate(self, base: str | None = None) -> None:
        self.palette.generate(base)

    def set_mode(self, mode: str) -> None:
        self.palette.mode = mode
        self.palette.generate()

    def set_hue(self, hue: float) -> None:
        from raugen_color.colors import hsv

        _hue, sat, val = hsv(self.palette.colors[0])
        self.palette.generate(from_hsv(hue, sat or 70, val or 80))

    def set_steps(self, count: int) -> None:
        self.palette.set_steps(count)

    def set_amount(self, value: int) -> None:
        self.palette.amount = value

    def set_position(self, value: str) -> None:
        self.palette.position = value

    def set_stops(self, positions: list[float] | None) -> None:
        if positions is not None:
            if (not isinstance(positions, list) or len(positions) != len(self.colors)
                    or any(type(p) not in (int, float) or not 0 <= p <= 100 for p in positions)
                    or positions != sorted(positions)):
                raise StudioError("Use one percentage per color, in order from 0 to 100.")
            positions = positions.copy()
        self.palette.stops = positions

    def vision_preview(self, mode: str) -> list[str]:
        if mode not in VISION:
            raise StudioError("Choose Protan, Deutan or Tritan.")
        return [simulate(color, mode) for color in self.colors]

    def set_angle(self, value: int) -> None:
        self.palette.angle = value

    def set_radial(self, radial: bool) -> None:
        self.palette.radial = radial

    def focus(self, index: int) -> None:
        if 0 <= index < len(self.palette.colors):
            self.palette.focus = index

    def apply_library_colors(self, colors: list[str]) -> str:
        if len(colors) == 1:
            self.palette.edit(self.palette.focus, colors[0])
            return f"Updated swatch {self.palette.focus + 1}"
        self.palette.replace(colors)
        return "Palette updated."

    def load_photo(self, path: str | Path) -> None:
        self.photo = open_photo(path)
        self.photo_path = Path(path)
        if self.palette.tool_id in {"image-color-palette-extractor", "palette-collage-maker"}:
            self.extract_palette()

    def sample(self, x: float, y: float) -> str | None:
        if self.photo is None:
            return None
        return sample(self.photo, x, y)

    def extract_palette(self, count: int | None = None) -> list[str]:
        if self.photo is None:
            raise StudioError("Open a photo first.")
        found = extract(self.photo, count or self.palette.amount)
        self.palette.apply_extracted(found)
        return found

    def save_palette(self) -> None:
        self.saved = remember(self.saved, self.palette.colors)
        if self.saved_path is not None:
            save_saved(self.saved_path, self.saved)

    def load_saved(self, colors: list[str]) -> None:
        self.palette.replace(colors)

    def delete_saved(self, row: int) -> None:
        if row < 0 or row >= len(self.saved):
            return
        self.saved = [colors for index, colors in enumerate(self.saved) if index != row]
        if self.saved_path is not None:
            save_saved(self.saved_path, self.saved)

    def contrast_report(self) -> list[dict]:
        """Return one row per pair, sorted by descending unrounded contrast."""
        rows = []
        for index, first in enumerate(self.colors):
            for other, second in enumerate(self.colors[index + 1:], index + 1):
                ratio = contrast(first, second)
                rows.append(dict(swatch_a=index + 1, color_a=first, swatch_b=other + 1,
                                 color_b=second, ratio=ratio, **wcag(ratio)))
        return sorted(rows, key=lambda row: row["ratio"], reverse=True)

    def export_contrast(self, path: str | Path) -> Path:
        rows = self.contrast_report()
        if not rows:
            raise StudioError("Add at least two swatches for a contrast report.")
        target = Path(path)
        with target.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        return target

    def export_palette(self, path: str | Path, fmt: str) -> Path:
        return export_palette(path, self.palette.colors, fmt, self.palette.css())

    def export_png(self, path: str | Path) -> Path:
        collage = self.palette.tool_id == "palette-collage-maker"
        return export_png(
            path,
            self.palette.colors,
            angle=self.palette.angle,
            gradient=self.palette.gradient,
            positions=self.palette.stops,
            radial=self.palette.radial,
            photo=self.photo if collage else None,
            position=self.palette.position,
        )

    def search_library(self, query: str = "", category: str = "") -> tuple[list[str], list[dict]]:
        tool_id = self.palette.tool_id
        if tool_id == "popular-colors":
            return ["All themes", *named_categories()], search_named(query, category)
        if tool_id == "popular-color-palettes":
            return ["All themes", *palette_categories()], search_palettes(query, category)
        return ["All themes"], search_gradients(query)

    def nearest_pantone(self, count: int = 5) -> list[dict]:
        return nearest_pantone(self.palette.colors[0], count)
