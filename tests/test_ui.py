import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel

from raugen_color.studio import STYLE, StudioWindow


def test_studio_window_layout(tmp_path: Path) -> None:
    app = QApplication.instance() or QApplication([])
    app.setStyleSheet(STYLE)
    window = StudioWindow(saved_path=tmp_path / "palettes.json")
    assert window.windowTitle() == "raugen-color"
    menus = [action.text() for action in window.menuBar().actions()]
    assert menus == ["File", "Edit", "Tools", "Help"]
    brand = window.menuBar().cornerWidget(Qt.Corner.TopLeftCorner)
    assert brand is window.brand
    brand_label = next(label for label in brand.findChildren(QLabel) if label.text() == "raugen-color")
    assert brand.width() >= brand_label.sizeHint().width()
    assert window.tool_list.count() == 16
    window.close()


def test_tools_and_saved_palette(tmp_path: Path) -> None:
    app = QApplication.instance() or QApplication([])
    app.setStyleSheet(STYLE)
    window = StudioWindow(saved_path=tmp_path / "palettes.json")
    window.resize(1280, 820)
    window.show()
    window.select_tool("popular-color-palettes")
    app.processEvents()
    assert window.library_list.count() > 10
    window.select_tool("color-wheel")
    app.processEvents()
    assert window.wheel.isVisible()
    window.select_tool("color-contrast-checker")
    app.processEvents()
    assert "Pass" in window.contrast_view.checks.text() or "Fail" in window.contrast_view.checks.text()
    window.select_tool("hex-to-pantone-converter")
    app.processEvents()
    assert window.match_list.count() == 5
    window.select_tool("image-color-palette-extractor")
    app.processEvents()
    assert len(window.palette_state.colors) >= 2
    window.save_palette()
    assert window.saved_list.count() == 1
    window.close()
