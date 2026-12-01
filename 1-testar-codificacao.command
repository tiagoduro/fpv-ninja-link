#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
echo "== Teste de codificacao (nao precisa de oculos) =="
echo "Isto confirma que o teu Mac produz video 1080p H.264 valido para os oculos."
echo
if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg nao encontrado. Instala com: brew install ffmpeg"; echo; read -r -p "Enter para fechar"; exit 1
fi
echo "--- 1) padrao sintetico (so o codificador) ---"
python3 eyepiece-pc/selftest.py --source test
echo
echo "--- 2) ecra real do Mac (precisa de permissao de Gravacao de Ecra) ---"
echo "Se pedir permissao, da ao Terminal em Definicoes > Privacidade > Gravacao de Ecra, e corre outra vez."
python3 eyepiece-pc/selftest.py --source desktop
echo
read -r -p "Terminado. Enter para fechar."
