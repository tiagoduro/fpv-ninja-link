# -*- mode: python ; coding: utf-8 -*-
import os
REPO = os.path.abspath(os.getcwd())

datas = [
    (os.path.join(REPO, 'goggles-mods', 'dist'), 'goggles-mods/dist'),
    (os.path.join(REPO, 'app', 'web'), 'web'),
]
for b in ('ffmpeg', 'adb', 'libusb-1.0.dylib', 'estrela_rot.png', 'sgl-capture'):
    p = os.path.join(REPO, 'app', 'bundle', b)
    if os.path.exists(p):
        datas.append((p, '.'))
for lic in ('LICENSE', 'NOTICE', 'THIRD_PARTY.md', 'README.md'):
    lp = os.path.join(REPO, lic)
    if os.path.exists(lp):
        datas.append((lp, '.'))

hidden = ['webview', 'webview.platforms.cocoa', 'Quartz',
          'pynput', 'pynput.keyboard', 'pynput.keyboard._darwin', 'pynput.mouse._darwin',
          'usb', 'usb.core', 'usb.util', 'usb.backend.libusb1',
          'goggleslink', 'shramko_mac', 'eyepiece_pc', 'deploy_goggles3',
          'duml', 'ep_protocol', 'annexb', '_paths']

a = Analysis(
    [os.path.join(REPO, 'app', 'ninja_app.py')],
    pathex=[os.path.join(REPO, 'app'), os.path.join(REPO, 'mac'),
            os.path.join(REPO, 'orchestrator'), os.path.join(REPO, 'eyepiece-pc')],
    binaries=[], datas=datas, hiddenimports=hidden,
    hookspath=[], runtime_hooks=[], excludes=['tkinter'], cipher=None,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=None)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='FPV Ninja Link',
          debug=False, strip=False, upx=False, console=False)
coll = COLLECT(exe, a.binaries, a.zipfiles, a.datas, strip=False, upx=False, name='FPV Ninja Link')
app = BUNDLE(coll, name='FPV Ninja Link.app',
             icon=os.path.join(REPO, 'app', 'icon.icns'),
             bundle_identifier='eu.flyreelstudio.fpvninjalink',
             info_plist={'NSHighResolutionCapable': True, 'LSMinimumSystemVersion': '12.0',
                         'CFBundleShortVersionString': '1.2', 'CFBundleVersion': '4.0'})
