
# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_all

customtkinter_datas, customtkinter_binaries, customtkinter_hiddenimports = (
    collect_all("customtkinter")
)

cryptography_datas, cryptography_binaries, cryptography_hiddenimports = (
    collect_all("cryptography")
)

datas = [
    ("resources", "resources"),
]

datas += customtkinter_datas
datas += cryptography_datas

binaries = []
binaries += customtkinter_binaries
binaries += cryptography_binaries

hiddenimports = []
hiddenimports += customtkinter_hiddenimports
hiddenimports += cryptography_hiddenimports

a = Analysis(
    ["src/pdf_vault/main.py"],
    pathex=["src"],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PDF_Vault",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="PDF_Vault",
)
