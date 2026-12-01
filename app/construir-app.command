#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
echo "== Construir a app Shramko Goggles Link (fase 1, sem assinatura) =="
echo
pick(){ for p in /opt/homebrew/bin/python3 /usr/bin/python3 python3; do "$p" -c 'import tkinter' 2>/dev/null && { echo "$p"; return; }; done; }
PY=$(pick)
if [ -z "$PY" ]; then
  echo "A instalar suporte de janela (python-tk)..."
  command -v brew >/dev/null 2>&1 && brew install python-tk 2>/dev/null
  PY=$(pick)
fi
[ -z "$PY" ] && { echo "Falta o tkinter. Corre:  brew install python-tk"; read -r -p "Enter"; exit 1; }
echo "python usado: $PY"
echo
echo "--- ambiente de build ---"
"$PY" -m venv .buildvenv
./.buildvenv/bin/pip -q install --upgrade pip
./.buildvenv/bin/pip -q install pyinstaller pyusb
echo "--- binarios a empacotar ---"
mkdir -p app/bundle
A="$HOME/Library/Android/sdk/platform-tools/adb"
[ -f "$A" ] && cp "$A" app/bundle/adb && echo "adb: ok"
for L in /opt/homebrew/lib/libusb-1.0.0.dylib /usr/local/lib/libusb-1.0.0.dylib; do
  [ -f "$L" ] && cp "$L" app/bundle/libusb-1.0.dylib && echo "libusb: ok" && break
done
if [ ! -f app/bundle/ffmpeg ]; then
  echo "ffmpeg estatico (para Macs sem homebrew)..."
  curl -fsSL -o app/bundle/ffmpeg "https://github.com/eugeneware/ffmpeg-static/releases/download/b6.0/ffmpeg-darwin-arm64" \
    && chmod +x app/bundle/ffmpeg && echo "ffmpeg: ok" \
    || { rm -f app/bundle/ffmpeg; echo "ffmpeg: nao consegui obter (a app usara o teu ffmpeg do homebrew para ja)"; }
fi
echo
echo "--- a construir ---"
rm -rf build "dist/FPV Ninja Link.app"
./.buildvenv/bin/pyinstaller --noconfirm --clean app/goggleslink.spec
echo
if [ -d "dist/FPV Ninja Link.app" ]; then
  echo "PRONTO:  dist/FPV Ninja Link.app"
  echo "Para testar: botao DIREITO na app > Abrir (ainda nao esta assinada)."
  open "$(pwd)/dist"
else
  echo "A construcao falhou. Copia o texto todo e manda ao Claude."
fi
read -r -p "Enter para fechar."
