# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for KeepNote (Python 3 / PyGObject GTK 3) on Windows.
Rewritten and modernized for Python 3 & GTK 3 by Jack Chahar <jackchahar59@gmail.com> (December 2026),
based on original KeepNote.
Run via:
    pyinstaller --noconfirm --clean pkg\\win\\keepnote.spec
or:
    pkg\\win\\build_win.bat
"""

import os
from PyInstaller.utils.hooks import collect_submodules

SPEC_DIR = os.path.abspath(SPECPATH)
ROOT_DIR = os.path.abspath(os.path.join(SPEC_DIR, "..", ".."))

datas = [
    (os.path.join(ROOT_DIR, "keepnote", "rc"), os.path.join("keepnote", "rc")),
    (os.path.join(ROOT_DIR, "keepnote", "images"), os.path.join("keepnote", "images")),
    (os.path.join(ROOT_DIR, "keepnote", "extensions"), os.path.join("keepnote", "extensions")),
    (os.path.join(ROOT_DIR, "keepnote", "server", "templates"), os.path.join("keepnote", "server", "templates")),
    (os.path.join(ROOT_DIR, "keepnote", "server", "static"), os.path.join("keepnote", "server", "static")),
    (os.path.join(ROOT_DIR, "LICENSE"), "."),
    (os.path.join(ROOT_DIR, "NOTICE"), "."),
]

hiddenimports = [
    "gi",
    "gi.repository.Gtk",
    "gi.repository.Gdk",
    "gi.repository.GdkPixbuf",
    "gi.repository.GLib",
    "gi.repository.GObject",
    "gi.repository.Gio",
    "gi.repository.Pango",
    "gi.repository.PangoCairo",
    "cairo",
    "sqlite3",
    "html.parser",
    "html.entities",
    "xml.dom.minidom",
    "xml.parsers.expat",
    "xml.sax.saxutils",
] + collect_submodules("keepnote")

a = Analysis(
    [os.path.join(ROOT_DIR, "bin", "keepnote")],
    pathex=[ROOT_DIR],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={
        "gi": {
            "icons": ["Adwaita", "hicolor"],
            "themes": ["Adwaita"],
        },
    },
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="keepnote",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=os.path.join(ROOT_DIR, "keepnote", "images", "keepnote.ico"),
)
