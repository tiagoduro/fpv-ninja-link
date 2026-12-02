#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
LOG="diag-usb.txt"
{
echo "===== ESTADO ANTES (o que esta a segurar os oculos) ====="
echo "--- processos FPV / ffmpeg / adb / GogglesView / worker ---"
ps -Ao pid,ppid,etime,command | grep -iE "FPV Ninja|ffmpeg|platform-tools/adb|adb -L|adb fork|adb server|GogglesView|goggleslink|eyepiece|shramko_mac|--worker" | grep -v grep || echo "(nenhum)"
echo
echo "--- app a correr (binario + ha quanto tempo arrancou) ---"
ps -Ao etime,command | grep "FPV Ninja Link.app/Contents/MacOS/FPV Ninja Link" | grep -v grep | grep -v -- "--worker" | head
echo
ADB="$HOME/Library/Android/sdk/platform-tools/adb"; [ -x "$ADB" ] || ADB=adb
echo "--- adb devices ---"; "$ADB" devices 2>&1
echo
echo "--- USB: oculos DJI presentes? ---"
system_profiler SPUSBDataType 2>/dev/null | grep -iE "DJI|Goggles|0x2ca3|Product ID|Vendor" | head -12
echo
echo "===== A LIBERTAR (matar orfaos + adb kill-server) ====="
pkill -f "Link --worker" 2>/dev/null && echo "- worker morto" || echo "- sem worker vivo"
pkill -f "avfoundation" 2>/dev/null && echo "- ffmpeg de captura morto" || echo "- sem ffmpeg de captura"
"$ADB" kill-server >/dev/null 2>&1 && echo "- adb kill-server feito (USB livre)"
echo
echo "PRONTO. Tenta agora o Live View ou o Jogar."
} | tee "$LOG"
read -r -p "Enter para fechar."
