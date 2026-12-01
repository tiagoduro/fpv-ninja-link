#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:/usr/local/lib:$DYLD_FALLBACK_LIBRARY_PATH"
export ADB_MDNS=0
PY=python3
[ -x ./.venv/bin/python3 ] && PY=./.venv/bin/python3
echo "== Shramko Goggles Link (Mac) - codificacao no chip Apple =="
echo "Deixa o processador livre para o jogo. Ordem: cabo, oculos ligados, depois o jogo."
echo
"$PY" mac/shramko_mac.py --encoder h264_videotoolbox --fps 60 "$@"
echo
read -r -p "Terminado. Enter para fechar."
