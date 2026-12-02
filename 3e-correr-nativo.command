#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:/usr/local/lib:$DYLD_FALLBACK_LIBRARY_PATH"
export ADB_MDNS=0
PY=python3
[ -x ./.venv/bin/python3 ] && PY=./.venv/bin/python3
echo "== Shramko Goggles Link (Mac) - motor NATIVO (ScreenCaptureKit + VideoToolbox) =="
echo "Captura na GPU, encode por hardware. Ordem: cabo, oculos ligados, depois o jogo."
echo
"$PY" mac/shramko_mac.py --capture native --fps 60 "$@"
echo
read -r -p "Terminado. Enter para fechar."
