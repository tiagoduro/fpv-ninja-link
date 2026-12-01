#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:/usr/local/lib:$DYLD_FALLBACK_LIBRARY_PATH"
export ADB_MDNS=0
PY=python3
[ -x ./.buildvenv/bin/python3 ] && PY=./.buildvenv/bin/python3
echo "A preparar a janela (primeira vez pode demorar um minuto)..."
"$PY" -c "import webview" 2>/dev/null || "$PY" -m pip install -q pywebview pyobjc-core pyobjc-framework-Cocoa pyobjc-framework-WebKit
"$PY" -c "import usb" 2>/dev/null || "$PY" -m pip install -q pyusb
echo "A abrir a FPV Ninja Link..."
"$PY" app/ninja_app.py
