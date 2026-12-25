from pathlib import Path

from PIL import Image

from raugen_color import engine, library
from raugen_color.model import Palette


def test_sample_and_extract_sample_photo() -> None:
    photo = engine.open_photo(library.SAMPLE_PHOTO)
    color = engine.sample(photo, 0.1, 0.1)
    assert color is not None and color.startswith("#")
    found = engine.extract(photo, 5)
    assert 2 <= len(found) <= 5
    assert all(item.startswith("#") and len(item) == 7 for item in found)


def test_exports_write_css_json_svg_and_png(tmp_path: Path) -> None:
    palette = Palette()
    css = engine.export_palette(tmp_path / "palette.css", palette.colors, "CSS", palette.css())
    text = css.read_text(encoding="utf-8")
    assert "--color-swatch-1:" in text
    assert "--gradient:" in text
    tailwind = engine.export_palette(tmp_path / "palette-tw.css", palette.colors, "Tailwind", palette.css())
    assert tailwind.read_text(encoding="utf-8").startswith("@theme")
    data = engine.export_palette(tmp_path / "palette.json", palette.colors, "JSON", palette.css())
    assert palette.colors[0] in data.read_text(encoding="utf-8")
    svg = engine.export_palette(tmp_path / "palette.svg", palette.colors, "SVG", palette.css())
    assert "<rect" in svg.read_text(encoding="utf-8")
    png = engine.export_png(tmp_path / "palette.png", palette.colors)
    image = Image.open(png)
    assert image.size == (1440, 810)
    gradient = engine.export_png(tmp_path / "gradient.png", palette.colors, gradient=True, angle=115)
    assert Image.open(gradient).size == (1440, 810)
    photo = engine.open_photo(library.SAMPLE_PHOTO)
    collage = engine.export_png(tmp_path / "collage.png", palette.colors, photo=photo, position="Right")
    composed = Image.open(collage)
    assert composed.size[0] > photo.size[0]
