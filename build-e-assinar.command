#!/bin/bash
cd "$(dirname "$0")" || exit 1
LOG="build-log.txt"
rm -f "$LOG"
{
  echo "=== INICIO BUILD $(date '+%H:%M:%S') ==="
  bash app/construir-dmg.command < /dev/null
  echo "=== ASSINAR + NOTARIZAR $(date '+%H:%M:%S') ==="
  bash app/assinar-notarizar.command < /dev/null
  echo "=== FIM $(date '+%H:%M:%S') ==="
} 2>&1 | tee "$LOG"
echo ""
echo "FEITO. Podes fechar esta janela."
read -r -p "Enter para fechar."
