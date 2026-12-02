#!/bin/bash
# Compila o helper nativo (ScreenCaptureKit + VideoToolbox) e mede-o SEM oculos.
# Mostra frames/s, quantos vieram do ecra, e o atraso do encoder. Parte do Shramko Goggles Link (AGPL-3.0).
cd "$(dirname "$0")" || exit 1
echo "== Medir captura nativa (sem oculos) =="
echo

if ! xcrun -f swiftc >/dev/null 2>&1 && ! command -v swiftc >/dev/null 2>&1; then
  echo "FALTA o compilador Swift (Command Line Tools da Apple)."
  echo "Corre uma vez:   xcode-select --install"
  echo "Carrega em 'Instalar', espera acabar, e volta a abrir este ficheiro."
  echo
  read -r -p "Enter para fechar."
  exit 1
fi

echo "swiftc: $(xcrun swiftc --version 2>&1 | head -1)"
echo "A compilar o helper..."
if ! bash ./build.sh ./sgl-capture 2>build-erro.txt; then
  echo "FALHOU a compilacao. Detalhe:"; cat build-erro.txt
  read -r -p "Enter para fechar."; exit 1
fi
echo "Compilado. A medir (4s por linha; a primeira vez o macOS pode pedir permissao de Gravacao de Ecra ao Terminal)..."
echo
bash ./bench.sh
echo
echo ">> Copia as linhas RESULT acima e manda-mas. <<"
read -r -p "Enter para fechar."
