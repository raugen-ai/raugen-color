# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).resolve().parent
ICON_DIR = ROOT / "packaging" / "icons"
APP_NAME = "raugen-color"

datas = [
    (str(ROOT / "raugen_color" / "data"), "raugen_color/data"),
    (str(ROOT / "raugen_color" / "web"), "raugen_color/web"),
]
binaries = []
hiddenimports = ["raugen_color.server", "raugen_color.studio"]

collected = collect_all("PIL")
datas += collected[0]
binaries += collected[1]
hiddenimports += collected[2]

icon = None
if (ICON_DIR / "studio.ico").exists():
    icon = str(ICON_DIR / "studio.ico")
elif (ICON_DIR / "studio.icns").exists():
    icon = str(ICON_DIR / "studio.icns")

a = Analysis(
    [str(ROOT / "raugen_color" / "__main__.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "pytest",
        "PySide6",
    ],
    noarchive=False,
)
from PyInstaller.config import CONF

sys.path.insert(0, str(ROOT / "packaging"))
from build_privacy import sanitize_analysis

sanitize_analysis(a, CONF["workpath"], CONF["code_cache"])
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
    icon=icon,
)
