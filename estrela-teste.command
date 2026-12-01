#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:/usr/local/lib:$DYLD_FALLBACK_LIBRARY_PATH"
export ADB_MDNS=0
PY=python3
[ -x ./.venv/bin/python3 ] && PY=./.venv/bin/python3
echo "== FPV Ninja Link - Estrela nos oculos =="
echo "Mostra a estrela a rodar dentro dos oculos (ecra de espera). Ctrl+C para parar."
echo
"$PY" mac/shramko_mac.py --encoder libx264 --fps 30 --source star "$@"
echo
read -r -p "Terminado. Enter para fechar."
