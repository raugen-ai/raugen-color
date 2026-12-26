import subprocess
import sys

from raugen_color import Engine, contrast, extract, harmonize, hex_color, open_photo
from raugen_color.library import SAMPLE_PHOTO


def test_import_does_not_load_the_desktop_window() -> None:
    script = (
        "import sys, raugen_color; "
        "assert 'raugen_color.studio' not in sys.modules; "
        "assert 'raugen_color.server' not in sys.modules; "
        "from raugen_color import Engine, contrast, harmonize, hex_color"
    )
    subprocess.check_call([sys.executable, "-c", script])


def test_library_color_and_photo_calls() -> None:
    assert hex_color("abc") == "#AABBCC"
    assert harmonize("#FF0000", "Triadic") == ["#FF0000", "#00FF00", "#0000FF"]
    assert contrast("#000000", "#FFFFFF") > 20
    colors = extract(open_photo(SAMPLE_PHOTO), 4)
    assert 2 <= len(colors) <= 4


def test_engine_generates_and_extracts(tmp_path) -> None:
    color = Engine(saved_path=tmp_path / "palettes.json")
    color.generate("#3366FF")
    assert len(color.colors) >= 2
    exported = color.export_palette(tmp_path / "palette.css", "CSS")
    assert "--color-swatch-1:" in exported.read_text(encoding="utf-8")
    found = color.extract_palette(4)
    assert 2 <= len(found) <= 4


def test_pair_report_sorts_by_ratio_and_keeps_swatch_positions(tmp_path):
    import csv

    engine = Engine(saved_path=tmp_path / "colors.json")
    engine.replace(["#777777", "#FFFFFF", "#000000", "#FFFFFF"])
    rows = engine.contrast_report()
    assert len(rows) == 6
    assert rows[0]["ratio"] == 21
    assert rows[-1]["ratio"] == 1
    assert (rows[-1]["swatch_a"], rows[-1]["swatch_b"]) == (2, 4)
    gray_on_white = next(r for r in rows if r["swatch_a"] == 1 and r["swatch_b"] == 2)
    assert gray_on_white["large_aa"] and not gray_on_white["normal_aa"]
    path = engine.export_contrast(tmp_path / "contrast.csv")
    with path.open(newline="") as handle:
        parsed = list(csv.DictReader(handle))
    assert len(parsed) == 6 and parsed[0]["normal_aaa"] == "True"


def test_gradient_positions_and_vision(tmp_path):
    import pytest
    from raugen_color.model import StudioError
    from raugen_color.engine import render_gradient

    color = Engine(tool_id="color-gradient-maker")
    color.replace(["#000000", "#FF0000", "#FFFFFF"])
    color.set_stops([0, 25, 100])
    assert "#FF0000 25%" in color.palette.css()
    image = render_gradient(color.colors, 90, False, 100, 10, color.palette.positions())
    assert image.getpixel((25, 5)) == (255, 0, 0)
    for mode in ("Protan", "Deutan", "Tritan"):
        preview = color.vision_preview(mode)
        assert preview[0] == "#000000" and preview[2] == "#FFFFFF"
        assert preview[1] != color.colors[1] == "#FF0000"
    with pytest.raises(StudioError):
        color.set_stops([5, 3, 90])
    assert color.palette.positions() == [0, 25, 100]
    color.add()
    assert color.palette.stops is None
