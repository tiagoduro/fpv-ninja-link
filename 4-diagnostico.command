#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:/usr/local/lib:$DYLD_FALLBACK_LIBRARY_PATH"
PY=python3
[ -x ./.venv/bin/python3 ] && PY=./.venv/bin/python3
echo "== Diagnostico USB dos oculos =="
echo "Nao muda nada nos oculos. Copia tudo o que aparecer e manda ao Claude."
echo
"$PY" mac/diagnostico.py
echo
read -r -p "Terminado. Enter para fechar."
