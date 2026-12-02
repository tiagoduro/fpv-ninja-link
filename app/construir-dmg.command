#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
echo "== Construir a FPV Ninja Link (app nova, para .dmg) =="
echo
PY=""
for p in /opt/homebrew/bin/python3 /usr/bin/python3 python3; do command -v "$p" >/dev/null 2>&1 && { PY="$p"; break; }; done
[ -z "$PY" ] && { echo "Sem python3."; read -r -p "Enter"; exit 1; }
echo "python: $PY"
echo "--- ambiente de build ---"
[ -d .buildvenv ] || "$PY" -m venv .buildvenv
./.buildvenv/bin/pip -q install --upgrade pip
./.buildvenv/bin/pip -q install pyinstaller pyusb pywebview pyobjc-core pyobjc-framework-Cocoa pyobjc-framework-WebKit pyobjc-framework-Quartz pynput
echo "--- binarios a empacotar ---"
mkdir -p app/bundle
A="$HOME/Library/Android/sdk/platform-tools/adb"; [ -f "$A" ] && cp "$A" app/bundle/adb
for L in /opt/homebrew/lib/libusb-1.0.0.dylib /usr/local/lib/libusb-1.0.0.dylib; do [ -f "$L" ] && cp "$L" app/bundle/libusb-1.0.dylib && break; done
bash macos-native/build.sh macos-native/sgl-capture >/dev/null 2>&1 && cp macos-native/sgl-capture app/bundle/sgl-capture && echo "sgl-capture: ok" || echo "sgl-capture: nao compilou (precisa Xcode CLT); motor nativo nao vai no build"
if [ ! -f app/bundle/ffmpeg ]; then
  curl -fsSL -o app/bundle/ffmpeg "https://github.com/eugeneware/ffmpeg-static/releases/download/b6.0/ffmpeg-darwin-arm64" && chmod +x app/bundle/ffmpeg || rm -f app/bundle/ffmpeg
fi
echo "--- a construir ---"
rm -rf build "dist/FPV Ninja Link.app" "dist/FPV Ninja Link"
./.buildvenv/bin/pyinstaller --noconfirm --clean app/ninja.spec
echo
if [ -d "dist/FPV Ninja Link.app" ]; then
  echo "PRONTO: dist/FPV Ninja Link.app"
  echo "Testa (botao direito > Abrir). Se abrir bem, corre o app/assinar-notarizar.command para o .dmg."
  open "$(pwd)/dist"
else
  echo "A construcao falhou. Copia o texto todo e manda ao Claude."
fi
read -r -p "Enter para fechar."
