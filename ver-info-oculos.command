#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:/usr/local/lib:$DYLD_FALLBACK_LIBRARY_PATH"
export ADB_MDNS=0
PY=python3
[ -x ./.venv/bin/python3 ] && PY=./.venv/bin/python3
echo "== Ver info dos oculos (SO LEITURA) =="
echo "Ordem: 1) liga o cabo ao Mac e aos oculos, 2) liga os oculos."
echo
"$PY" inventario.py "$@"
echo
read -r -p "Terminado. Enter para fechar."
