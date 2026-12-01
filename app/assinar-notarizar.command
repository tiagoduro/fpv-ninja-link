#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
APP="dist/FPV Ninja Link.app"
ENT="app/entitlements.plist"
DMG="dist/FPV Ninja Link.dmg"
PROF="ninja"

echo "== Assinar + notarizar a FPV Ninja Link =="
echo
[ -d "$APP" ] || { echo "Nao encontro $APP. Corre primeiro o construir-dmg.command."; read -r -p "Enter"; exit 1; }
ID=$(security find-identity -v -p codesigning | grep "Developer ID Application" | head -1 | sed -E 's/.*"([^"]*)".*/\1/')
[ -z "$ID" ] && { echo "Sem certificado 'Developer ID Application' instalado."; read -r -p "Enter"; exit 1; }
echo "Identidade: $ID"

echo "--- a assinar TODOS os binarios internos (dylibs, .so, ffmpeg, adb, python...) ---"
find "$APP" -type f | while IFS= read -r f; do
  if file "$f" 2>/dev/null | grep -q "Mach-O"; then
    codesign --force --options runtime --timestamp --sign "$ID" "$f" >/dev/null 2>&1 || true
  fi
done
echo "--- a assinar o executavel principal + a app ---"
find "$APP/Contents/MacOS" -type f -perm -111 -print0 2>/dev/null | while IFS= read -r -d '' f; do
  codesign --force --options runtime --timestamp --entitlements "$ENT" --sign "$ID" "$f" >/dev/null 2>&1 || true
done
codesign --force --options runtime --timestamp --entitlements "$ENT" --sign "$ID" "$APP"
codesign --verify --strict --verbose=2 "$APP" && echo "assinatura OK"

echo "--- a criar o DMG ---"
rm -f "$DMG"
hdiutil create -volname "FPV Ninja Link" -srcfolder "$APP" -ov -format UDZO "$DMG" >/dev/null && echo "DMG criado"

echo "--- a notarizar (pode demorar alguns minutos) ---"
SUB=$(xcrun notarytool submit "$DMG" --keychain-profile "$PROF" --wait 2>&1)
echo "$SUB"
if xcrun stapler staple "$DMG" 2>/dev/null; then
  xcrun stapler staple "$APP" 2>/dev/null
  echo
  echo "PRONTO e NOTARIZADO: $DMG  -  abre sem avisos."
else
  SID=$(echo "$SUB" | awk -F': ' '/  id:/{print $2; exit}')
  echo
  echo "NOTARIZACAO FALHOU. Motivo detalhado da Apple:"
  [ -n "$SID" ] && xcrun notarytool log "$SID" --keychain-profile "$PROF" 2>&1
  echo "(copia este texto e manda ao Claude)"
fi
read -r -p "Enter para fechar."
