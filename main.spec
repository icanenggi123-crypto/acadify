# -*- mode: python ; coding: utf-8 -*-

# Build one-file ACADIFY. credentials.json is the OAuth client configuration;
# do not include token.json in this build.

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('maskot.png', '.'),
        ('acadify.ico', '.'),
        ('credentials.json', '.'),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='Acadify',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
