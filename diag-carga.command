#!/bin/bash
cd "$(dirname "$0")" || exit 1
LOG="diag-carga.txt"
{
echo "=== Chip / nucleos ==="
sysctl -n machdep.cpu.brand_string 2>/dev/null
echo "nucleos totais: $(sysctl -n hw.ncpu)  (performance: $(sysctl -n hw.perflevel0.physicalcpu 2>/dev/null)  eficiencia: $(sysctl -n hw.perflevel1.physicalcpu 2>/dev/null))"
echo
echo "=== Top processos por CPU (num M1 de 8 nucleos, 800% = tudo) ==="
ps -A -o %cpu,%mem,comm -r | head -12
echo
echo "=== Carga media do sistema (1/5/15 min) ==="
uptime | sed 's/.*averages/load/'
} | tee "$LOG"
read -r -p "Enter para fechar."
