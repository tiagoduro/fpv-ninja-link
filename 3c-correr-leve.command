#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:/usr/local/lib:$DYLD_FALLBACK_LIBRARY_PATH"
export ADB_MDNS=0
PY=python3
[ -x ./.venv/bin/python3 ] && PY=./.venv/bin/python3
echo "== Shramko Goggles Link (Mac) - leve para jogo (chip Apple, bitrate baixo) =="
echo "Chip Apple deixa o processador livre; bitrate baixo deixa os oculos descodificar rapido."
echo
"$PY" mac/shramko_mac.py --encoder h264_videotoolbox --fps 60 --mbit 15 "$@"
echo
read -r -p "Terminado. Enter para fechar."
