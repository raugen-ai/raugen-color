"""Photo sampling, palette extraction, and file export."""

from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

from raugen_color.colors import rgb, to_hex
from raugen_color.model import StudioError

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


def render_gradient(colors: list[str], angle: float, radial: bool, width: int, height: int) -> Image.Image:
    stops = [rgb(color) for color in colors]
    pixels = bytearray(width * height * 3)
    last = max(1, len(stops) - 1)
    if radial:
        cx, cy = width / 2, height / 2
        radius = math.hypot(width, height) / 2 or 1
        for y in range(height):
            row = y * width * 3
            for x in range(width):
                t = min(1.0, math.hypot(x - cx, y - cy) / radius)
                scaled = t * last
                index = min(last - 1, int(scaled)) if last else 0
                local = scaled - index
                start, end = stops[index], stops[min(index + 1, len(stops) - 1)]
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
            scaled = t * last
            index = min(last - 1, int(scaled)) if last else 0
            local = scaled - index
            start, end = stops[index], stops[min(index + 1, len(stops) - 1)]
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
    radial: bool = False,
    photo: Image.Image | None = None,
    position: str = "Bottom",
) -> Path:
    target = Path(path)
    if photo is not None:
        image = render_collage(photo, colors, position)
    elif gradient:
        image = render_gradient(colors, angle, radial, 1440, 810)
    else:
        image = render_palette(colors)
    image.save(target, format="PNG")
    return target
