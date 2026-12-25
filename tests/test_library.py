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
