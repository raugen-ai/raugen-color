"""Generate the studio app icons used by the packaged builds."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
ICON_DIR = ROOT / "icons"
SIZES = (16, 32, 48, 64, 128, 256, 512, 1024)
SWATCHES = (
    (244, 63, 94, 255),
    (249, 115, 22, 255),
    (234, 179, 8, 255),
    (34, 197, 94, 255),
    (14, 165, 233, 255),
    (99, 102, 241, 255),
)


def draw_icon(size: int) -> Image.Image:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    radius = max(3, size // 6)
    draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=(9, 9, 11, 255))
    inset = max(3, size // 7)
    gap = max(1, size // 32)
    cell = (size - inset * 2 - gap * 2) // 3
    for index, color in enumerate(SWATCHES):
        row, col = divmod(index, 3)
        left = inset + col * (cell + gap)
        top = inset + row * (cell + gap)
        draw.rounded_rectangle((left, top, left + cell, top + cell), radius=max(1, cell // 5), fill=color)
    return image


def main() -> None:
    ICON_DIR.mkdir(parents=True, exist_ok=True)
    images = [draw_icon(size) for size in SIZES]
    images[-2].save(ICON_DIR / "studio.png")
    images[-2].save(
        ICON_DIR / "studio.ico",
        format="ICO",
        sizes=[(size, size) for size in (16, 32, 48, 64, 128, 256)],
    )
    iconset = ICON_DIR / "studio.iconset"
    iconset.mkdir(exist_ok=True)
    for size in (16, 32, 128, 256, 512):
        draw_icon(size).save(iconset / f"icon_{size}x{size}.png")
        draw_icon(size * 2).save(iconset / f"icon_{size}x{size}@2x.png")
    print(f"Wrote icons in {ICON_DIR}")


if __name__ == "__main__":
    main()
