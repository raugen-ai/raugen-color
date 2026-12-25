import subprocess
import sys

from raugen_color import contrast, extract, harmonize, hex_color, open_photo
from raugen_color.library import SAMPLE_PHOTO


def test_import_does_not_load_the_desktop_window() -> None:
    script = (
        "import sys, raugen_color; "
        "assert 'raugen_color.studio' not in sys.modules; "
        "assert 'PySide6' not in sys.modules; "
        "from raugen_color import contrast, harmonize, hex_color"
    )
    subprocess.check_call([sys.executable, "-c", script])


def test_library_color_and_photo_calls() -> None:
    assert hex_color("abc") == "#AABBCC"
    assert harmonize("#FF0000", "Triadic") == ["#FF0000", "#00FF00", "#0000FF"]
    assert contrast("#000000", "#FFFFFF") > 20
    colors = extract(open_photo(SAMPLE_PHOTO), 4)
    assert 2 <= len(colors) <= 4
