#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
echo "== Instalar dependencias do Shramko Goggles Link =="
echo
if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew nao encontrado. Instala em https://brew.sh e corre isto outra vez."; read -r -p "Enter"; exit 1
fi
echo "--- libusb ---"
brew list libusb >/dev/null 2>&1 && echo "libusb ja instalado." || brew install libusb
echo "--- ambiente python (pyusb) ---"
[ -d .venv ] || python3 -m venv .venv
./.venv/bin/pip install -q --upgrade pip
./.venv/bin/pip install -q pyusb
echo
echo "Feito. Agora liga o cabo, depois liga os oculos, e abre o 3-correr.command"
read -r -p "Enter para fechar."
