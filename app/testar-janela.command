#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:/usr/local/lib:$DYLD_FALLBACK_LIBRARY_PATH"
PY=python3
[ -x ./.buildvenv/bin/python3 ] && PY=./.buildvenv/bin/python3
"$PY" app/goggleslink.py
