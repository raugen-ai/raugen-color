"""Qt desktop color studio."""

from __future__ import annotations

import math
import sys
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (
    QAction,
    QColor,
    QDragEnterEvent,
    QDropEvent,
    QImage,
    QKeySequence,
    QLinearGradient,
    QMouseEvent,
    QPainter,
    QPen,
    QPixmap,
    QRadialGradient,
)
from PySide6.QtWidgets import (
    QApplication,
    QColorDialog,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSlider,
    QSpinBox,
    QSplitter,
    QStatusBar,
    QTextEdit,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from raugen_color import engine, library
from raugen_color.colors import (
    HARMONIES,
    cmyk,
    contrast,
    from_cmyk,
    from_hsv,
    hsv,
    ink,
    rgb,
    to_hex,
    wcag,
)
from raugen_color.model import (
    DEFAULT_TOOL,
    TOOLS,
    Palette,
    StudioError,
    load_saved,
    parse_palette_text,
    remember,
    save_saved,
    tool,
)

STYLE = """
QMainWindow, QWidget { background: #09090b; color: #e4e4e7; font-size: 12px; }
QMenuBar { background: #09090b; border-bottom: 1px solid #27272a; padding: 2px 6px; }
QMenuBar::item { padding: 4px 10px; color: #d4d4d8; }
QMenuBar::item:selected { background: #27272a; color: white; }
QMenu { background: #18181b; border: 1px solid #3f3f46; padding: 4px 0; }
QMenu::item { padding: 5px 18px; }
QMenu::item:selected { background: #4f46e5; color: white; }
QToolBar { background: #18181b; border-bottom: 1px solid #27272a; spacing: 4px; padding: 4px 8px; }
QToolButton { background: transparent; color: #d4d4d8; border: 0; padding: 5px 6px; border-radius: 4px; }
QToolButton:hover { background: #27272a; color: white; }
QPushButton { background: #09090b; color: #d4d4d8; border: 1px solid #27272a; border-radius: 4px; padding: 5px 8px; }
QPushButton:hover { border-color: #3f3f46; color: white; }
QPushButton#primary { background: #4f46e5; color: white; border: 0; font-weight: 600; padding: 6px 12px; }
QPushButton#primary:hover { background: #6366f1; }
QLineEdit, QSpinBox, QComboBox, QTextEdit { background: #09090b; color: #e4e4e7; border: 1px solid #27272a; border-radius: 4px; padding: 3px 6px; }
QListWidget { background: #18181b; border: 0; }
QListWidget::item { padding: 6px; }
QListWidget::item:selected { background: #1e1b4b; color: #e0e7ff; border: 1px solid #6366f1; }
QStatusBar { background: #09090b; color: #71717a; border-top: 1px solid #27272a; }
QSplitter::handle { background: #27272a; }
QLabel#muted { color: #71717a; }
QLabel#title { color: white; font-weight: 700; }
QSlider::groove:horizontal { height: 4px; background: #27272a; }
QSlider::handle:horizontal { width: 12px; margin: -5px 0; background: #6366f1; border-radius: 6px; }
"""

PHOTO_FILTER = "Images (*.png *.jpg *.jpeg *.webp *.gif *.bmp *.tif *.tiff)"
SAVED_PATH = Path.home() / ".config" / "raugen-color" / "palettes.json"


def pixmap_from_image(image) -> QPixmap:
    rgba = image.convert("RGBA")
    qimage = QImage(rgba.tobytes(), rgba.width, rgba.height, QImage.Format.Format_RGBA8888)
    return QPixmap.fromImage(qimage.copy())


def wheel_image(size: int = 320) -> QImage:
    table = []
    for hue in range(360):
        row = []
        for sat in range(101):
            red, green, blue = rgb(from_hsv(hue, sat, 100))
            row.append(bytes((blue, green, red, 255)))
        table.append(row)
    center = (size - 1) / 2
    radius = size / 2 - 1
    pixels = bytearray(size * size * 4)
    for y in range(size):
        dy = (y - center) / radius
        row = y * size * 4
        for x in range(size):
            dx = (x - center) / radius
            dist = math.hypot(dx, dy)
            if dist > 1:
                continue
            hue = int((math.degrees(math.atan2(dx, -dy)) + 360) % 360)
            sat = min(100, int(dist * 100))
            offset = row + x * 4
            pixels[offset : offset + 4] = table[hue][sat]
    image = QImage(bytes(pixels), size, size, size * 4, QImage.Format.Format_ARGB32)
    return image.copy()


class ColorWheel(QWidget):
    picked = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setMinimumSize(260, 260)
        self.colors: list[str] = []
        self._wheel = QPixmap()
        self.setCursor(Qt.CursorShape.CrossCursor)

    def set_colors(self, colors: list[str]) -> None:
        self.colors = list(colors)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self._wheel.isNull():
            self._wheel = QPixmap.fromImage(wheel_image())
        side = min(self.width(), self.height()) - 8
        origin = QPointF((self.width() - side) / 2, (self.height() - side) / 2)
        rect = QRectF(origin.x(), origin.y(), side, side)
        painter.drawPixmap(rect.toRect(), self._wheel)
        center = rect.center()
        radius = side / 2
        painter.setPen(QPen(QColor("#ffffff"), 2))
        for color in self.colors:
            hue, sat, _ = hsv(color)
            px = center.x() + math.sin(math.radians(hue)) * (sat / 100) * radius * 0.98
            py = center.y() - math.cos(math.radians(hue)) * (sat / 100) * radius * 0.98
            painter.setBrush(QColor(color))
            painter.drawEllipse(QPointF(px, py), 8, 8)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        side = min(self.width(), self.height()) - 8
        cx = self.width() / 2
        cy = self.height() / 2
        dx = (event.position().x() - cx) / (side / 2)
        dy = (event.position().y() - cy) / (side / 2)
        dist = math.hypot(dx, dy)
        if dist > 1:
            return
        hue = (math.degrees(math.atan2(dx, -dy)) + 360) % 360
        self.picked.emit(from_hsv(hue, min(100.0, dist * 100), 100))


class PhotoView(QLabel):
    sampled = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumHeight(240)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self._image = None
        self._pixmap = QPixmap()

    def set_photo(self, image) -> None:
        if image is self._image and not self._pixmap.isNull():
            self._refresh()
            return
        self._image = image
        self._pixmap = pixmap_from_image(image)
        self._refresh()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._refresh()

    def _refresh(self) -> None:
        if self._pixmap.isNull():
            self.setText("Open a photo to sample colors.")
            return
        scaled = self._pixmap.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.setPixmap(scaled)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._image is None or self.pixmap() is None or self.pixmap().isNull():
            return
        shown = self.pixmap()
        x0 = (self.width() - shown.width()) / 2
        y0 = (self.height() - shown.height()) / 2
        x = (event.position().x() - x0) / shown.width()
        y = (event.position().y() - y0) / shown.height()
        if not (0 <= x <= 1 and 0 <= y <= 1):
            return
        color = engine.sample(self._image, x, y)
        if color:
            self.sampled.emit(color)


class SwatchBar(QWidget):
    chosen = Signal(int)

    def __init__(self) -> None:
        super().__init__()
        self.colors: list[str] = []
        self.setFixedHeight(56)

    def set_colors(self, colors: list[str]) -> None:
        self.colors = list(colors)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        if not self.colors:
            return
        painter = QPainter(self)
        width = self.width() / len(self.colors)
        for i, color in enumerate(self.colors):
            painter.fillRect(QRectF(i * width, 0, width + 1, self.height()), QColor(color))
            painter.setPen(QColor(ink(color)))
            if len(self.colors) < 7:
                painter.drawText(QRectF(i * width, 0, width, self.height()), Qt.AlignmentFlag.AlignCenter, color)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if not self.colors:
            return
        index = min(len(self.colors) - 1, max(0, int(event.position().x() / (self.width() / len(self.colors)))))
        self.chosen.emit(index)


class GradientView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setMinimumHeight(180)
        self.colors = ["#000000", "#FFFFFF"]
        self.angle = 115
        self.radial = False

    def set_gradient(self, colors: list[str], angle: float, radial: bool) -> None:
        self.colors = list(colors)
        self.angle = angle
        self.radial = radial
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        rect = QRectF(self.rect())
        if self.radial:
            gradient = QRadialGradient(rect.center(), math.hypot(rect.width(), rect.height()) / 2)
        else:
            radians = math.radians(self.angle)
            dx, dy = math.sin(radians), -math.cos(radians)
            length = (abs(rect.width() * dx) + abs(rect.height() * dy)) / 2
            gradient = QLinearGradient(
                rect.center().x() - dx * length,
                rect.center().y() - dy * length,
                rect.center().x() + dx * length,
                rect.center().y() + dy * length,
            )
        last = max(1, len(self.colors) - 1)
        for i, color in enumerate(self.colors):
            gradient.setColorAt(i / last, QColor(color))
        painter.fillRect(rect, gradient)


class PalettePreview(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.colors = ["#493DAC", "#8974FD", "#E6DFFF", "#FF885F", "#FFCFA1"]
        self.setMinimumHeight(280)

    def set_colors(self, colors: list[str]) -> None:
        self.colors = list(colors)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        colors = self.colors
        base, accent = colors[0], colors[-1]
        light = ink(base)
        painter.fillRect(self.rect(), QColor(base))
        cx = self.width() * 0.72
        cy = self.height() * 0.48
        for i in range(16):
            painter.save()
            painter.translate(cx, cy)
            painter.rotate(i * 22.5)
            painter.setBrush(QColor(colors[1 + (i % (len(colors) - 1))]))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(QPointF(0, -70), 36, 90)
            painter.restore()
        painter.setBrush(QColor(base))
        painter.drawEllipse(QPointF(cx, cy), 42, 42)
        painter.setBrush(QColor(accent))
        painter.drawEllipse(QPointF(cx, cy), 26, 26)
        fade = QLinearGradient(0, 0, self.width(), 0)
        fade.setColorAt(0.25, QColor(base))
        fade.setColorAt(0.68, QColor(0, 0, 0, 0))
        painter.fillRect(self.rect(), fade)
        painter.setPen(QColor(light))
        painter.drawText(24, 36, "STUDIO NORTH")
        font = painter.font()
        title = painter.font()
        title.setPointSize(28)
        title.setBold(True)
        painter.setFont(title)
        painter.drawText(24, 120, "Objects")
        painter.drawText(24, 158, "in bloom")
        painter.setFont(font)
        painter.setBrush(QColor(accent))
        painter.setPen(Qt.PenStyle.NoPen)
        button = QRectF(24, self.height() - 64, 168, 32)
        painter.drawRoundedRect(button, 16, 16)
        painter.setPen(QColor(ink(accent)))
        painter.drawText(button, Qt.AlignmentFlag.AlignCenter, "View collection")


class ContrastView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        self.sample = QLabel("The morning edition\n\nCompare this paragraph with the headline. Check how the colors feel at a smaller size.")
        self.sample.setWordWrap(True)
        self.sample.setMinimumHeight(140)
        self.sample.setContentsMargins(18, 18, 18, 18)
        self.score = QLabel()
        self.score.setObjectName("title")
        self.checks = QLabel()
        self.checks.setWordWrap(True)
        layout.addWidget(self.sample)
        layout.addWidget(self.score)
        layout.addWidget(self.checks)

    def set_pair(self, fg: str, bg: str) -> None:
        score = contrast(fg, bg)
        flags = wcag(score)
        self.sample.setStyleSheet(f"background: {bg}; color: {fg}; font-size: 18px; border-radius: 8px;")
        self.score.setText(f"{math.floor(score * 100) / 100}:1")
        rows = []
        for label, aa, aaa in (("Normal text", flags["normal_aa"], flags["normal_aaa"]), ("Large text", flags["large_aa"], flags["large_aaa"])):
            rows.append(f"{label}: AA {'Pass' if aa else 'Fail'} · AAA {'Pass' if aaa else 'Fail'}")
        self.checks.setText("\n".join(rows))


class StudioWindow(QMainWindow):
    def __init__(self, saved_path: Path | None = None) -> None:
        super().__init__()
        self.setWindowTitle("raugen-color")
        self.resize(1280, 820)
        self.palette_state = Palette(DEFAULT_TOOL)
        self.saved_path = saved_path or SAVED_PATH
        self.saved = load_saved(self.saved_path)
        self.photo = engine.open_photo(library.SAMPLE_PHOTO)
        self.photo_path = library.SAMPLE_PHOTO
        self._building = False
        self._build_menu()
        self._build_toolbar()
        self._build_body()
        self.setStatusBar(QStatusBar())
        self.setAcceptDrops(True)
        self.refresh()

    def _build_menu(self) -> None:
        file_menu = self.menuBar().addMenu("File")
        file_menu.addAction("Open photo…", self.open_photo, QKeySequence.StandardKey.Open)
        file_menu.addAction("Export PNG…", self.export_png, QKeySequence("Ctrl+E"))
        export_menu = file_menu.addMenu("Export palette")
        for fmt in ("CSS", "Tailwind", "JSON", "SVG"):
            export_menu.addAction(fmt, lambda checked=False, name=fmt: self.export_palette(name))
        file_menu.addSeparator()
        file_menu.addAction("Quit", self.close, QKeySequence.StandardKey.Quit)

        edit_menu = self.menuBar().addMenu("Edit")
        edit_menu.addAction("Copy palette", self.copy_palette, QKeySequence.StandardKey.Copy)
        edit_menu.addAction("Save palette", self.save_palette, QKeySequence.StandardKey.Save)
        edit_menu.addAction("Shuffle", self.shuffle)
        edit_menu.addAction("Reset palette", self.reset_palette)
        edit_menu.addAction("Add swatch", self.add_swatch)

        tools_menu = self.menuBar().addMenu("Tools")
        current_group = ""
        for item in TOOLS:
            if item["group"] != current_group:
                if current_group:
                    tools_menu.addSeparator()
                current_group = item["group"]
            tools_menu.addAction(item["title"], lambda checked=False, tool_id=item["id"]: self.select_tool(tool_id))

        help_menu = self.menuBar().addMenu("Help")
        help_menu.addAction("User guide", self.show_help)
        help_menu.addAction("About raugen-color", self.show_about)

        brand = QWidget()
        brand_layout = QHBoxLayout(brand)
        brand_layout.setContentsMargins(8, 0, 12, 0)
        label = QLabel("raugen-color")
        label.setObjectName("title")
        brand_layout.addWidget(label)
        self.brand = brand
        self.menuBar().setCornerWidget(brand, Qt.Corner.TopLeftCorner)

    def _build_toolbar(self) -> None:
        bar = QToolBar("Studio")
        bar.setMovable(False)
        self.addToolBar(bar)
        bar.addAction("Open photo", self.open_photo)
        bar.addAction("Save palette", self.save_palette)
        bar.addAction("Copy", self.copy_palette)
        bar.addAction("Shuffle", self.shuffle)
        bar.addAction("Export PNG", self.export_png)
        self.tool_box = QComboBox()
        for item in TOOLS:
            self.tool_box.addItem(item["title"], item["id"])
        self.tool_box.currentIndexChanged.connect(self._tool_changed)
        bar.addWidget(self.tool_box)

    def _build_body(self) -> None:
        splitter = QSplitter()
        self.setCentralWidget(splitter)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(10, 10, 10, 10)
        self.tool_list = QListWidget()
        for item in TOOLS:
            row = QListWidgetItem(item["title"])
            row.setToolTip(f"{item['group']}: {item['description']}")
            row.setData(Qt.ItemDataRole.UserRole, item["id"])
            self.tool_list.addItem(row)
        self.tool_list.currentRowChanged.connect(self._tool_row_changed)
        left_layout.addWidget(QLabel("Tools"))
        self.tool_list.setMinimumHeight(220)
        left_layout.addWidget(self.tool_list, 1)
        self.tool_title = QLabel()
        self.tool_title.setObjectName("title")
        self.tool_title.setWordWrap(True)
        self.tool_help = QLabel()
        self.tool_help.setObjectName("muted")
        self.tool_help.setWordWrap(True)
        left_layout.addWidget(self.tool_title)
        left_layout.addWidget(self.tool_help)

        self.base_edit = QLineEdit()
        self.base_edit.editingFinished.connect(self._base_edited)
        pick = QPushButton("Pick color")
        pick.clicked.connect(self.pick_base)
        base_row = QHBoxLayout()
        base_row.addWidget(self.base_edit, 1)
        base_row.addWidget(pick)
        left_layout.addWidget(QLabel("Base color"))
        left_layout.addLayout(base_row)

        self.channel_box = QWidget()
        self.channel_form = QFormLayout(self.channel_box)
        self.channel_spins: list[QSpinBox] = []
        left_layout.addWidget(self.channel_box)

        self.harmony_panel = QWidget()
        harmony_layout = QVBoxLayout(self.harmony_panel)
        harmony_layout.setContentsMargins(0, 0, 0, 0)
        self.harmony_box = QComboBox()
        self.harmony_box.addItems(list(HARMONIES))
        self.harmony_box.currentTextChanged.connect(self._harmony_changed)
        self.hue_slider = QSlider(Qt.Orientation.Horizontal)
        self.hue_slider.setRange(0, 359)
        self.hue_slider.valueChanged.connect(self._hue_changed)
        self.generate_btn = QPushButton("Generate palette")
        self.generate_btn.setObjectName("primary")
        self.generate_btn.clicked.connect(self.generate_palette)
        harmony_layout.addWidget(QLabel("Harmony"))
        harmony_layout.addWidget(self.harmony_box)
        harmony_layout.addWidget(QLabel("Hue"))
        harmony_layout.addWidget(self.hue_slider)
        harmony_layout.addWidget(self.generate_btn)
        left_layout.addWidget(self.harmony_panel)

        self.gradient_panel = QWidget()
        gradient_layout = QVBoxLayout(self.gradient_panel)
        gradient_layout.setContentsMargins(0, 0, 0, 0)
        self.gradient_type = QComboBox()
        self.gradient_type.addItems(["Linear", "Radial"])
        self.gradient_type.currentTextChanged.connect(self._gradient_type_changed)
        self.angle_slider = QSlider(Qt.Orientation.Horizontal)
        self.angle_slider.setRange(0, 360)
        self.angle_slider.valueChanged.connect(self._angle_changed)
        gradient_layout.addWidget(QLabel("Gradient type"))
        gradient_layout.addWidget(self.gradient_type)
        self.direction_label = QLabel("Direction")
        gradient_layout.addWidget(self.direction_label)
        gradient_layout.addWidget(self.angle_slider)
        left_layout.addWidget(self.gradient_panel)

        self.step_panel = QWidget()
        step_layout = QVBoxLayout(self.step_panel)
        step_layout.setContentsMargins(0, 0, 0, 0)
        self.step_slider = QSlider(Qt.Orientation.Horizontal)
        self.step_slider.setRange(2, 12)
        self.step_slider.valueChanged.connect(self._steps_changed)
        step_layout.addWidget(QLabel("Steps"))
        step_layout.addWidget(self.step_slider)
        left_layout.addWidget(self.step_panel)

        self.photo_panel = QWidget()
        photo_layout = QVBoxLayout(self.photo_panel)
        photo_layout.setContentsMargins(0, 0, 0, 0)
        open_photo = QPushButton("Open photo")
        open_photo.clicked.connect(self.open_photo)
        self.amount_slider = QSlider(Qt.Orientation.Horizontal)
        self.amount_slider.setRange(2, 12)
        self.amount_slider.valueChanged.connect(self._amount_changed)
        self.extract_btn = QPushButton("Extract palette")
        self.extract_btn.setObjectName("primary")
        self.extract_btn.clicked.connect(self.extract_palette)
        self.position_box = QComboBox()
        self.position_box.addItems(["Bottom", "Right"])
        self.position_box.currentTextChanged.connect(self._position_changed)
        photo_layout.addWidget(open_photo)
        photo_layout.addWidget(QLabel("Your photo stays on this device. Click the photo to sample a pixel."))
        self.amount_label = QLabel("Colors to extract")
        photo_layout.addWidget(self.amount_label)
        photo_layout.addWidget(self.amount_slider)
        photo_layout.addWidget(self.extract_btn)
        self.position_label = QLabel("Swatch position")
        photo_layout.addWidget(self.position_label)
        photo_layout.addWidget(self.position_box)
        left_layout.addWidget(self.photo_panel)

        self.paste_panel = QWidget()
        paste_layout = QVBoxLayout(self.paste_panel)
        paste_layout.setContentsMargins(0, 0, 0, 0)
        self.paste = QTextEdit()
        self.paste.setPlaceholderText("#253659, #41C9AB, #FFDF84")
        self.paste.setFixedHeight(72)
        self.preview_btn = QPushButton("Preview colors")
        self.preview_btn.setObjectName("primary")
        self.preview_btn.clicked.connect(self.preview_paste)
        paste_layout.addWidget(QLabel("Hex colors"))
        paste_layout.addWidget(self.paste)
        paste_layout.addWidget(self.preview_btn)
        left_layout.addWidget(self.paste_panel)

        self.values = QLabel()
        self.values.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        left_layout.addWidget(self.values)
        left.setMinimumWidth(300)
        left.setMaximumWidth(340)
        splitter.addWidget(left)

        center = QWidget()
        center_layout = QVBoxLayout(center)
        self.strip = SwatchBar()
        self.strip.chosen.connect(self._strip_chosen)
        center_layout.addWidget(self.strip)
        self.wheel = ColorWheel()
        self.wheel.picked.connect(self._wheel_picked)
        self.gradient_view = GradientView()
        self.photo_view = PhotoView()
        self.photo_view.sampled.connect(self._photo_sampled)
        self.contrast_view = ContrastView()
        self.palette_preview = PalettePreview()
        self.library_search = QLineEdit()
        self.library_search.setPlaceholderText("Search names or hex codes")
        self.library_search.textChanged.connect(self.refresh_library)
        self.library_category = QComboBox()
        self.library_category.currentTextChanged.connect(self.refresh_library)
        self.library_list = QListWidget()
        self.library_list.itemClicked.connect(self._library_chosen)
        library_bar = QHBoxLayout()
        library_bar.addWidget(self.library_search, 1)
        library_bar.addWidget(self.library_category)
        self.library_panel = QWidget()
        library_layout = QVBoxLayout(self.library_panel)
        library_layout.setContentsMargins(0, 0, 0, 0)
        library_layout.addLayout(library_bar)
        library_layout.addWidget(self.library_list, 1)
        self.match_list = QListWidget()
        self.match_list.itemClicked.connect(self._match_chosen)
        self.match_note = QLabel("Approximate screen comparison against curated swatches. Check a physical color guide before printing.")
        self.match_note.setObjectName("muted")
        self.match_note.setWordWrap(True)
        self.match_panel = QWidget()
        match_layout = QVBoxLayout(self.match_panel)
        match_layout.setContentsMargins(0, 0, 0, 0)
        match_layout.addWidget(QLabel("Closest Pantone references"))
        match_layout.addWidget(self.match_list, 1)
        match_layout.addWidget(self.match_note)
        self.preview_stack_host = QVBoxLayout()
        for widget in (
            self.wheel,
            self.gradient_view,
            self.photo_view,
            self.contrast_view,
            self.palette_preview,
            self.library_panel,
            self.match_panel,
        ):
            center_layout.addWidget(widget, 1)
        splitter.addWidget(center)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.addWidget(QLabel("Working palette"))
        self.swatch_list = QListWidget()
        self.swatch_list.currentRowChanged.connect(self._swatch_focused)
        right_layout.addWidget(self.swatch_list, 1)
        swatch_buttons = QHBoxLayout()
        for text, slot in (("Add", self.add_swatch), ("Up", lambda: self.move_swatch(-1)), ("Down", lambda: self.move_swatch(1)), ("Remove", self.remove_swatch)):
            button = QPushButton(text)
            button.clicked.connect(slot)
            swatch_buttons.addWidget(button)
        right_layout.addLayout(swatch_buttons)
        export_row = QHBoxLayout()
        for fmt in ("CSS", "Tailwind", "JSON", "SVG"):
            button = QPushButton(fmt)
            button.clicked.connect(lambda checked=False, name=fmt: self.export_palette(name))
            export_row.addWidget(button)
        right_layout.addLayout(export_row)
        right_layout.addWidget(QLabel("Saved on this device"))
        self.saved_list = QListWidget()
        self.saved_list.itemClicked.connect(self._saved_chosen)
        right_layout.addWidget(self.saved_list, 1)
        delete_saved = QPushButton("Delete saved palette")
        delete_saved.clicked.connect(self.delete_saved)
        right_layout.addWidget(delete_saved)
        right.setMinimumWidth(240)
        splitter.addWidget(right)
        splitter.setStretchFactor(1, 1)

    def notify(self, message: str) -> None:
        self.statusBar().showMessage(message, 2800)

    def select_tool(self, tool_id: str) -> None:
        self.palette_state.select_tool(tool_id)
        if self.palette_state.photo_tool and self.photo is None:
            self.photo = engine.open_photo(library.SAMPLE_PHOTO)
        if tool_id in {"image-color-palette-extractor", "palette-collage-maker"}:
            try:
                self.palette_state.apply_extracted(engine.extract(self.photo, self.palette_state.amount))
            except StudioError:
                pass
        self.refresh()

    def _tool_changed(self, index: int) -> None:
        if self._building or index < 0:
            return
        self.select_tool(self.tool_box.itemData(index))

    def _tool_row_changed(self, row: int) -> None:
        if self._building or row < 0:
            return
        self.select_tool(self.tool_list.item(row).data(Qt.ItemDataRole.UserRole))

    def refresh(self) -> None:
        self._building = True
        state = self.palette_state
        current = tool(state.tool_id)
        self.tool_title.setText(current["title"])
        self.tool_help.setText(current["description"])
        index = next(i for i, item in enumerate(TOOLS) if item["id"] == state.tool_id)
        self.tool_box.setCurrentIndex(index)
        self.tool_list.setCurrentRow(index)
        self.base_edit.setText(state.colors[0])
        self.values.setText(
            f"HEX {state.colors[0]}\nRGB {', '.join(str(v) for v in rgb(state.colors[0]))}\n"
            f"HSV {', '.join(str(round(v)) for v in hsv(state.colors[0]))}\n"
            f"CMYK {', '.join(str(round(v)) for v in cmyk(state.colors[0]))}"
        )
        self._refresh_channels()
        harmony = state.tool_id in {"color-wheel", "color-palette-generator"}
        self.harmony_panel.setVisible(harmony)
        self.harmony_box.setCurrentText(state.mode)
        self.hue_slider.setValue(round(hsv(state.colors[0])[0]))
        gradient = state.gradient
        self.gradient_panel.setVisible(gradient)
        self.direction_label.setVisible(not state.radial)
        self.angle_slider.setVisible(not state.radial)
        self.gradient_type.setCurrentText("Radial" if state.radial else "Linear")
        self.angle_slider.setValue(state.angle)
        self.step_panel.setVisible(state.ramp)
        self.step_slider.setValue(len(state.colors))
        photo = state.photo_tool
        picker = state.tool_id == "image-color-picker"
        collage = state.tool_id == "palette-collage-maker"
        self.photo_panel.setVisible(photo)
        self.amount_label.setVisible(not picker)
        self.amount_slider.setVisible(not picker)
        self.extract_btn.setVisible(not picker)
        self.position_label.setVisible(collage)
        self.position_box.setVisible(collage)
        self.amount_slider.setValue(state.amount)
        self.position_box.setCurrentText(state.position)
        self.paste_panel.setVisible(state.tool_id == "palette-viewer")
        self.channel_box.setVisible(state.convert)

        self.strip.set_colors(state.colors)
        self.strip.setVisible(not collage and not state.convert)
        self.wheel.setVisible(state.tool_id == "color-wheel")
        self.wheel.set_colors(state.colors)
        self.gradient_view.setVisible(gradient or state.ramp)
        if state.ramp:
            self.gradient_view.set_gradient([state.colors[0], state.colors[-1]], 90, False)
        else:
            self.gradient_view.set_gradient(state.colors, state.angle, state.radial)
        self.photo_view.setVisible(photo)
        if photo:
            self.photo_view.set_photo(self.photo)
        self.contrast_view.setVisible(state.tool_id == "color-contrast-checker")
        if state.tool_id == "color-contrast-checker":
            self.contrast_view.set_pair(state.colors[0], state.colors[1])
        preview = state.tool_id in {"color-palette-generator", "palette-viewer"}
        self.palette_preview.setVisible(preview)
        if preview:
            self.palette_preview.set_colors(state.colors)
        explore = current["group"] == "Explore"
        self.library_panel.setVisible(explore)
        if explore:
            self.refresh_library()
        self.match_panel.setVisible(state.convert)
        if state.convert:
            self.refresh_matches()
        self._refresh_swatches()
        self._refresh_saved()
        pair = contrast(state.colors[0], state.colors[1] if len(state.colors) > 1 else state.colors[0])
        self.statusBar().showMessage(f"{current['title']}  ·  {len(state.colors)} swatches  ·  {pair:.2f}:1 first pair")
        self._building = False

    def _refresh_channels(self) -> None:
        while self.channel_form.rowCount():
            self.channel_form.removeRow(0)
        self.channel_spins = []
        tool_id = self.palette_state.tool_id
        if tool_id.startswith("rgb"):
            labels, values, maxima = ["R", "G", "B"], rgb(self.palette_state.colors[0]), [255, 255, 255]
        elif tool_id.startswith("hsv"):
            labels, values, maxima = ["H", "S", "V"], [round(v) for v in hsv(self.palette_state.colors[0])], [360, 100, 100]
        elif tool_id.startswith("cmyk"):
            labels, values, maxima = ["C", "M", "Y", "K"], [round(v) for v in cmyk(self.palette_state.colors[0])], [100, 100, 100, 100]
        else:
            return
        for label, value, maximum in zip(labels, values, maxima):
            spin = QSpinBox()
            spin.setRange(0, maximum)
            spin.setValue(int(value))
            spin.valueChanged.connect(self._channels_changed)
            self.channel_form.addRow(label, spin)
            self.channel_spins.append(spin)

    def refresh_library(self) -> None:
        if self._building and self.library_list.count() and not self.library_search.text() and self.library_category.count():
            pass
        tool_id = self.palette_state.tool_id
        query = self.library_search.text()
        category = self.library_category.currentText()
        if category == "All themes":
            category = ""
        self.library_category.blockSignals(True)
        self.library_category.clear()
        if tool_id == "popular-colors":
            categories = ["All themes", *library.named_categories()]
            rows = library.search_named(query, category)
        elif tool_id == "popular-color-palettes":
            categories = ["All themes", *library.palette_categories()]
            rows = library.search_palettes(query, category)
        else:
            categories = ["All themes"]
            rows = library.search_gradients(query)
        self.library_category.addItems(categories)
        if category:
            self.library_category.setCurrentText(category)
        self.library_category.setVisible(tool_id != "popular-color-gradient")
        self.library_category.blockSignals(False)
        self.library_list.clear()
        for item in rows:
            colors = item["colors"] if "colors" in item else [item["hex"]]
            label = item["name"] + "  " + " ".join(colors)
            row = QListWidgetItem(label)
            row.setData(Qt.ItemDataRole.UserRole, colors)
            row.setBackground(QColor(colors[0]))
            row.setForeground(QColor(ink(colors[0])))
            self.library_list.addItem(row)

    def refresh_matches(self) -> None:
        self.match_list.clear()
        for item in library.nearest_pantone(self.palette_state.colors[0]):
            row = QListWidgetItem(f"{item['name']}  {item['code']}  {item['hex']}")
            row.setData(Qt.ItemDataRole.UserRole, item)
            row.setBackground(QColor(item["hex"]))
            row.setForeground(QColor(ink(item["hex"])))
            self.match_list.addItem(row)

    def _refresh_swatches(self) -> None:
        self.swatch_list.blockSignals(True)
        self.swatch_list.clear()
        for color in self.palette_state.colors:
            row = QListWidgetItem(color)
            row.setBackground(QColor(color))
            row.setForeground(QColor(ink(color)))
            self.swatch_list.addItem(row)
        self.swatch_list.setCurrentRow(self.palette_state.focus)
        self.swatch_list.blockSignals(False)

    def _refresh_saved(self) -> None:
        self.saved_list.clear()
        for index, colors in enumerate(self.saved):
            row = QListWidgetItem(f"{index + 1}.  " + " ".join(colors))
            row.setData(Qt.ItemDataRole.UserRole, colors)
            self.saved_list.addItem(row)

    def _base_edited(self) -> None:
        if self._building:
            return
        try:
            if self.palette_state.tool_id in {"color-wheel", "color-palette-generator"}:
                self.palette_state.generate(self.base_edit.text())
            else:
                self.palette_state.edit(0, self.base_edit.text())
        except StudioError as exc:
            self.notify(str(exc))
        self.refresh()

    def pick_base(self) -> None:
        color = QColorDialog.getColor(QColor(self.palette_state.colors[0]), self, "Base color")
        if color.isValid():
            self.base_edit.setText(color.name().upper())
            self._base_edited()

    def _harmony_changed(self, mode: str) -> None:
        if self._building or not mode:
            return
        self.palette_state.mode = mode
        self.palette_state.generate()
        self.refresh()

    def _hue_changed(self, value: int) -> None:
        if self._building:
            return
        _, sat, val = hsv(self.palette_state.colors[0])
        self.palette_state.generate(from_hsv(value, sat or 70, val or 80))
        self.refresh()

    def generate_palette(self) -> None:
        import random

        self.palette_state.generate(from_hsv(random.random() * 360, 45 + random.random() * 45, 65 + random.random() * 35))
        self.refresh()

    def _gradient_type_changed(self, value: str) -> None:
        if self._building:
            return
        self.palette_state.radial = value == "Radial"
        self.refresh()

    def _angle_changed(self, value: int) -> None:
        if self._building:
            return
        self.palette_state.angle = value
        self.refresh()

    def _steps_changed(self, value: int) -> None:
        if self._building:
            return
        self.palette_state.set_steps(value)
        self.refresh()

    def _amount_changed(self, value: int) -> None:
        if self._building:
            return
        self.palette_state.amount = value

    def _position_changed(self, value: str) -> None:
        if self._building:
            return
        self.palette_state.position = value

    def _channels_changed(self) -> None:
        if self._building or not self.channel_spins:
            return
        values = [spin.value() for spin in self.channel_spins]
        tool_id = self.palette_state.tool_id
        if tool_id.startswith("rgb"):
            color = to_hex(values)
        elif tool_id.startswith("hsv"):
            color = from_hsv(*values)
        else:
            color = from_cmyk(values)
        self.palette_state.edit(0, color)
        self.refresh()

    def preview_paste(self) -> None:
        try:
            self.palette_state.replace(parse_palette_text(self.paste.toPlainText()))
        except StudioError as exc:
            self.notify(str(exc))
            return
        self.refresh()

    def _library_chosen(self, item: QListWidgetItem) -> None:
        colors = item.data(Qt.ItemDataRole.UserRole)
        try:
            if len(colors) == 1:
                self.palette_state.edit(self.palette_state.focus, colors[0])
                self.notify(f"Updated swatch {self.palette_state.focus + 1}")
            else:
                self.palette_state.replace(colors)
        except StudioError as exc:
            self.notify(str(exc))
        self.refresh()

    def _match_chosen(self, item: QListWidgetItem) -> None:
        match = item.data(Qt.ItemDataRole.UserRole)
        QApplication.clipboard().setText(match["code"])
        self.notify(f"Copied {match['code']}")

    def _photo_sampled(self, color: str) -> None:
        self.palette_state.edit(0, color)
        self.notify(f"Sampled {color}")
        self.refresh()

    def _wheel_picked(self, color: str) -> None:
        self.palette_state.generate(color)
        self.refresh()

    def _strip_chosen(self, index: int) -> None:
        self.palette_state.focus = index
        QApplication.clipboard().setText(self.palette_state.colors[index])
        self.notify(f"Copied {self.palette_state.colors[index]}")
        self.refresh()

    def _swatch_focused(self, row: int) -> None:
        if row >= 0:
            self.palette_state.focus = row

    def add_swatch(self) -> None:
        try:
            self.palette_state.add()
        except StudioError as exc:
            self.notify(str(exc))
        self.refresh()

    def remove_swatch(self) -> None:
        try:
            self.palette_state.remove(self.palette_state.focus)
        except StudioError as exc:
            self.notify(str(exc))
        self.refresh()

    def move_swatch(self, offset: int) -> None:
        self.palette_state.move(self.palette_state.focus, offset)
        self.refresh()

    def shuffle(self) -> None:
        self.palette_state.shuffle()
        self.refresh()

    def reset_palette(self) -> None:
        self.palette_state.reset()
        self.refresh()

    def copy_palette(self) -> None:
        QApplication.clipboard().setText(", ".join(self.palette_state.colors))
        self.notify("Copied palette.")

    def save_palette(self) -> None:
        self.saved = remember(self.saved, self.palette_state.colors)
        try:
            save_saved(self.saved_path, self.saved)
        except OSError:
            self.notify("This device could not save your palette.")
            return
        self.notify("Saved palettes updated on this device.")
        self.refresh()

    def _saved_chosen(self, item: QListWidgetItem) -> None:
        try:
            self.palette_state.replace(item.data(Qt.ItemDataRole.UserRole))
        except StudioError as exc:
            self.notify(str(exc))
        self.refresh()

    def delete_saved(self) -> None:
        row = self.saved_list.currentRow()
        if row < 0:
            return
        self.saved = [colors for i, colors in enumerate(self.saved) if i != row]
        save_saved(self.saved_path, self.saved)
        self.refresh()

    def open_photo(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Open photo", "", PHOTO_FILTER)
        if path:
            self.load_photo(path)

    def load_photo(self, path: str) -> None:
        try:
            self.photo = engine.open_photo(path)
        except StudioError as exc:
            self.notify(str(exc))
            return
        self.photo_path = Path(path)
        if self.palette_state.tool_id in {"image-color-palette-extractor", "palette-collage-maker"}:
            try:
                self.palette_state.apply_extracted(engine.extract(self.photo, self.palette_state.amount))
            except StudioError as exc:
                self.notify(str(exc))
        self.refresh()

    def extract_palette(self) -> None:
        try:
            self.palette_state.apply_extracted(engine.extract(self.photo, self.palette_state.amount))
        except StudioError as exc:
            self.notify(str(exc))
        self.refresh()

    def export_palette(self, fmt: str) -> None:
        suffix = "css" if fmt in {"CSS", "Tailwind"} else fmt.lower()
        path, _ = QFileDialog.getSaveFileName(self, f"Export {fmt}", f"palette.{suffix}")
        if not path:
            return
        engine.export_palette(path, self.palette_state.colors, fmt, self.palette_state.css())
        self.notify(f"Saved {Path(path).name}")

    def export_png(self) -> None:
        collage = self.palette_state.tool_id == "palette-collage-maker"
        name = "collage.png" if collage else "gradient.png" if self.palette_state.gradient else "palette.png"
        path, _ = QFileDialog.getSaveFileName(self, "Export PNG", name, "PNG (*.png)")
        if not path:
            return
        engine.export_png(
            path,
            self.palette_state.colors,
            angle=self.palette_state.angle,
            gradient=self.palette_state.gradient,
            radial=self.palette_state.radial,
            photo=self.photo if collage else None,
            position=self.palette_state.position,
        )
        self.notify(f"Saved {Path(path).name}")

    def show_help(self) -> None:
        QMessageBox.information(
            self,
            "raugen-color",
            "Choose a tool on the left, edit the working palette, and export CSS, Tailwind, JSON, SVG, or PNG.\n"
            "Open a photo to sample or extract colors. Photos stay on this device.\n"
            "Pantone matches are approximate comparisons against a curated reference list.",
        )

    def show_about(self) -> None:
        QMessageBox.information(
            self,
            "About raugen-color",
            "raugen-color is a desktop color studio.\n"
            "Browse palettes, build harmonies, extract colors from a photo, check contrast, and export swatches.\n\n"
            "Online studio: https://raugen.com/ai-studio/color-studio",
        )

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:  # noqa: N802
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent) -> None:  # noqa: N802
        paths = [url.toLocalFile() for url in event.mimeData().urls() if url.isLocalFile()]
        if paths:
            self.load_photo(paths[0])


def main() -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("raugen-color")
    app.setApplicationDisplayName("raugen-color")
    app.setStyleSheet(STYLE)
    window = StudioWindow()
    window.show()
    return app.exec()
