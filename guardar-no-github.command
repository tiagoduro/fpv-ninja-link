#!/bin/bash
cd "$(dirname "$0")" || exit 1
echo "== Guardar o trabalho do motor nativo no GitHub (branch main) =="
echo
echo "--- a adicionar alteracoes ---"
git add -A
echo
echo "--- a commitar ---"
MSG="$(mktemp)"
cat > "$MSG" <<'MSG_EOF'
Motor de captura nativo (ScreenCaptureKit + VideoToolbox) no Mac

Captura na GPU + encode por hardware, liberta o M1 no simulador.
- macos-native/: sgl-capture (fonte Swift), build.sh, bench.sh, validate.py
- eyepiece-pc/flvdemux.py: NativeDemuxer (registos SGLF)
- eyepiece-pc/eyepiece_pc.py: caminho --capture native (aditivo; ffmpeg intacto)
- app: modo "jogo" usa o motor nativo; binario empacotado no .app no build
- 3e-correr-nativo.command: lancador do motor nativo

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Qv6zgeRMfHpYtk8qBw8wzg
MSG_EOF
git commit -F "$MSG"; rm -f "$MSG"
echo
echo "--- a enviar para o GitHub ---"
git push origin HEAD
echo
echo "Feito. Ve em: https://github.com/tiagoduro/fpv-ninja-link"
read -r -p "Enter para fechar."
