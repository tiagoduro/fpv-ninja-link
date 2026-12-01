#!/bin/bash
echo "A libertar os oculos (parar servico Mac->oculos como deve de ser)..."
# 1) matar o worker da app (se ainda estiver vivo)
pkill -f "Link --worker" 2>/dev/null && echo "- worker parado"
# 2) matar qualquer ffmpeg de captura de ecra orfao
pkill -f "avfoundation" 2>/dev/null && echo "- ffmpeg (captura) parado"
# 3) libertar o USB: o adb estava a segurar a ligacao aos oculos
for A in "$HOME/Library/Android/sdk/platform-tools/adb" "/opt/homebrew/bin/adb" "/usr/local/bin/adb" "adb"; do
  if [ -x "$A" ] || command -v "$A" >/dev/null 2>&1; then
    "$A" kill-server >/dev/null 2>&1 && { echo "- adb parado ($A) -> USB livre"; break; }
  fi
done
echo ""
echo "Pronto. Abre agora o 'Live View Drone'."
echo "(Se ainda disser ocupado, desliga e volta a ligar o cabo dos oculos.)"
