from raugen_color.colors import (
    cmyk,
    contrast,
    dominant,
    from_cmyk,
    from_hsv,
    harmonize,
    hex_color,
    hsv,
    steps,
)
from raugen_color.library import NAMED_COLORS, PALETTES, GRADIENTS, PANTONE, nearest_pantone, search_palettes
from raugen_color.model import TOOLS, Palette, parse_palette_text, remember


def test_sixteen_tools() -> None:
    assert len(TOOLS) == 16
    assert len({tool["id"] for tool in TOOLS}) == 16


def test_collections_loaded() -> None:
    assert len(NAMED_COLORS) >= 400
    assert len(PALETTES) >= 300
    assert len(GRADIENTS) >= 100
    assert len({item["code"] for item in PANTONE}) == len(PANTONE)
    assert search_palettes("Ocean")[0]["name"] == "Ocean Breeze"


def test_conversion_covers_neutral_saturated_black_and_mixed_colors() -> None:
    assert hex_color("abc") == "#AABBCC"
    assert hex_color("not-a-hex") is None
    for color in ["#000000", "#FFFFFF", "#FF0000", "#00FF00", "#0000FF", "#8756E2", "#4A4A4A"]:
        hue, sat, val = hsv(color)
        assert from_hsv(hue, sat, val) == color
        assert from_cmyk(cmyk(color)) == color


def test_gradients_harmony_and_contrast() -> None:
    assert steps("#000000", "#FFFFFF", 3) == ["#000000", "#808080", "#FFFFFF"]
    assert harmonize("#FF0000", "Triadic") == ["#FF0000", "#00FF00", "#0000FF"]
    assert contrast("#FFFFFF", "#000000") == 21
    assert contrast("#AA4321", "#AA4321") == 1


def test_palette_extraction_ignores_transparent_pixels() -> None:
    pixels = bytes([0, 0, 0, 0, 255, 0, 0, 255, 0, 0, 255, 255, 255, 0, 0, 255])
    assert dominant(pixels, 2) == ["#FF0000", "#0000FF"]


def test_pantone_match_prefers_the_same_swatch() -> None:
    match = nearest_pantone("#0F4C81")[0]
    assert match["code"] == "19-4052"
    assert match["name"] == "Classic Blue"


def test_palette_text_and_saved_limit() -> None:
    assert parse_palette_text("#253659, #41C9AB, #FFDF84") == ["#253659", "#41C9AB", "#FFDF84"]
    saved = []
    for i in range(30):
        saved = remember(saved, [f"#{i:02X}0000", "#FFFFFF"])
    assert len(saved) == 24
    palette = Palette("color-gradient-palette-maker")
    assert len(palette.colors) == 6
    palette.set_steps(4)
    assert palette.colors[0] == "#360C61"
    assert palette.colors[-1] == "#FFAB67"
