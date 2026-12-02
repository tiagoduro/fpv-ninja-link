#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export GH_PROMPT_DISABLED=1
CID="178c6fc778ccc68e1d6a"
LOG="git-atualizar.txt"; : > "$LOG"
say(){ echo "$@" | tee -a "$LOG"; }

# Se o gh ja estiver autenticado (login guardado), salta a autorizacao.
if ! gh auth status >/dev/null 2>&1; then
  say "A pedir codigo de dispositivo ao GitHub..."
  R=$(curl -sS -X POST https://github.com/login/device/code -H "Accept: application/json" -d "client_id=$CID" --data-urlencode "scope=repo read:org")
  DC=$(printf '%s' "$R" | python3 -c "import sys,json;print(json.load(sys.stdin).get('device_code',''))")
  UC=$(printf '%s' "$R" | python3 -c "import sys,json;print(json.load(sys.stdin).get('user_code',''))")
  IV=$(printf '%s' "$R" | python3 -c "import sys,json;print(json.load(sys.stdin).get('interval',5))")
  [ -z "$DC" ] && { say "Falhou pedir codigo: $R"; read -r -p "Enter"; exit 1; }
  printf '%s' "$UC" > code.txt
  say "CODIGO: $UC   ->  autoriza em https://github.com/login/device"
  TOKEN=""
  for i in $(seq 1 180); do
    sleep "${IV:-5}"
    T=$(curl -sS -X POST https://github.com/login/oauth/access_token -H "Accept: application/json" -d "client_id=$CID" -d "device_code=$DC" -d "grant_type=urn:ietf:params:oauth:grant-type:device_code")
    TOKEN=$(printf '%s' "$T" | python3 -c "import sys,json;print(json.load(sys.stdin).get('access_token',''))")
    ERR=$(printf '%s' "$T" | python3 -c "import sys,json;print(json.load(sys.stdin).get('error',''))")
    [ -n "$TOKEN" ] && break
    [ "$ERR" = "expired_token" ] && { say "O codigo expirou."; read -r -p "Enter"; exit 1; }
    [ "$ERR" = "access_denied" ] && { say "Recusado."; read -r -p "Enter"; exit 1; }
  done
  [ -z "$TOKEN" ] && { say "Sem autorizacao a tempo."; read -r -p "Enter"; exit 1; }
  rm -f code.txt
  # guarda o login para a proxima (fica no keychain do gh, no teu Mac)
  printf '%s' "$TOKEN" | gh auth login --with-token >>"$LOG" 2>&1 && say "Login do GitHub guardado." || { export GH_TOKEN="$TOKEN"; say "A usar sessao temporaria."; }
fi

say "A enviar o DMG novo para o Release v1.0 (substitui o anterior)..."
gh release upload v1.0 "dist/FPV Ninja Link.dmg" --clobber >>"$LOG" 2>&1 && say "FEITO: DMG atualizado no GitHub." || say "ERRO no upload (ver git-atualizar.txt)."
read -r -p "Enter"
