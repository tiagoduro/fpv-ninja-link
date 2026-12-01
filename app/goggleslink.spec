# -*- mode: python ; coding: utf-8 -*-
import os
REPO = os.path.abspath(os.getcwd())

datas = [(os.path.join(REPO, 'goggles-mods', 'dist'), 'goggles-mods/dist')]
for _lic in ('LICENSE', 'NOTICE', 'THIRD_PARTY.md', 'README.md'):
    _lp = os.path.join(REPO, _lic)
    if os.path.exists(_lp):
        datas.append((_lp, '.'))
for b in ('ffmpeg', 'adb', 'libusb-1.0.dylib'):
    p = os.path.join(REPO, 'app', 'bundle', b)
    if os.path.exists(p):
        datas.append((p, '.'))

a = Analysis(
    [os.path.join(REPO, 'app', 'goggleslink.py')],
    pathex=[os.path.join(REPO, 'mac'), os.path.join(REPO, 'orchestrator'), os.path.join(REPO, 'eyepiece-pc')],
    binaries=[],
    datas=datas,
    hiddenimports=['usb', 'usb.core', 'usb.util', 'usb.backend.libusb1',
                   'shramko_mac', 'eyepiece_pc', 'deploy_goggles3', 'duml', 'ep_protocol', 'annexb', '_paths'],
    hookspath=[], runtime_hooks=[], excludes=[], cipher=None,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=None)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='FPV Ninja Link',
          debug=False, strip=False, upx=False, console=False)
coll = COLLECT(exe, a.binaries, a.zipfiles, a.datas, strip=False, upx=False, name='FPV Ninja Link')
app = BUNDLE(coll, name='FPV Ninja Link.app',
             icon=os.path.join(REPO, 'app', 'icon.icns'),
             bundle_identifier='eu.flyreelstudio.fpvninjalink',
             info_plist={
                 'NSHighResolutionCapable': True,
                 'LSMinimumSystemVersion': '12.0',
                 'CFBundleShortVersionString': '1.0',
                 'CFBundleVersion': '1.0',
             })
