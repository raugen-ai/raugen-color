from pathlib import Path

from raugen_color.library import SAMPLE_PHOTO
from raugen_color.server import StudioApp


def test_studio_tools_and_saved_palette(tmp_path: Path) -> None:
    app = StudioApp(saved_path=tmp_path / "palettes.json")
    assert len(app.state()["tools"]) == 16
    palettes = app.action({"op": "select_tool", "id": "popular-color-palettes"})
    assert len(palettes["library"]) > 10
    wheel = app.action({"op": "select_tool", "id": "color-wheel"})
    assert wheel["tool"] == "color-wheel"
    contrast = app.action({"op": "select_tool", "id": "color-contrast-checker"})
    assert contrast["contrast"]["score"] > 1
    pantone = app.action({"op": "select_tool", "id": "hex-to-pantone-converter"})
    assert len(pantone["pantone"]) == 5
    extracted = app.action({"op": "select_tool", "id": "image-color-palette-extractor"})
    assert len(extracted["colors"]) >= 2
    saved = app.action({"op": "save"})
    assert len(saved["saved"]) == 1
    photo = app.photo_png()
    assert photo.startswith(b"\x89PNG")
    preview = app.preview_png()
    assert preview.startswith(b"\x89PNG")
    exported, mime = app.export_file("css")
    assert mime.startswith("text/plain")
    assert "--color-swatch-1:" in exported.read_text(encoding="utf-8")
    opened = app.open_files([(SAMPLE_PHOTO.name, SAMPLE_PHOTO.read_bytes())])
    assert opened["photo"] == SAMPLE_PHOTO.name


def test_hue_control_tracks_the_first_swatch_when_focus_changes(tmp_path: Path) -> None:
    app = StudioApp(saved_path=tmp_path / "palettes.json")
    app.action({"op": "edit", "index": 0, "color": "#00FF00"})
    app.action({"op": "edit", "index": 1, "color": "#0000FF"})
    state = app.action({"op": "focus", "index": 1})
    assert state["values"]["hsv"][0] == 240
    assert state["base_hue"] == 120
