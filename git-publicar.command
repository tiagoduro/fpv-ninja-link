#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export GH_PROMPT_DISABLED=1
CID="178c6fc778ccc68e1d6a"   # client_id publico do GitHub CLI
LOG="git-publicar.txt"; : > "$LOG"
say(){ echo "$@" | tee -a "$LOG"; }

pkill -f "gh auth login" 2>/dev/null

say "== Publicar FPV Ninja Link no GitHub =="
say "A pedir codigo de dispositivo ao GitHub..."
R=$(curl -sS -X POST https://github.com/login/device/code -H "Accept: application/json" -d "client_id=$CID" -d "scope=repo")
DC=$(printf '%s' "$R" | python3 -c "import sys,json;print(json.load(sys.stdin).get('device_code',''))")
UC=$(printf '%s' "$R" | python3 -c "import sys,json;print(json.load(sys.stdin).get('user_code',''))")
IV=$(printf '%s' "$R" | python3 -c "import sys,json;print(json.load(sys.stdin).get('interval',5))")
if [ -z "$DC" ] || [ -z "$UC" ]; then say "Falhou pedir o codigo. Resposta: $R"; read -r -p "Enter"; exit 1; fi
printf '%s' "$UC" > code.txt
say "CODIGO: $UC   ->  autoriza em https://github.com/login/device"

say "A aguardar autorizacao (ate 15 min)..."
TOKEN=""
for i in $(seq 1 180); do
  sleep "${IV:-5}"
  T=$(curl -sS -X POST https://github.com/login/oauth/access_token -H "Accept: application/json" -d "client_id=$CID" -d "device_code=$DC" -d "grant_type=urn:ietf:params:oauth:grant-type:device_code")
  TOKEN=$(printf '%s' "$T" | python3 -c "import sys,json;print(json.load(sys.stdin).get('access_token',''))")
  ERR=$(printf '%s' "$T" | python3 -c "import sys,json;print(json.load(sys.stdin).get('error',''))")
  [ -n "$TOKEN" ] && break
  case "$ERR" in
    authorization_pending) : ;;
    slow_down) IV=$((IV+5)) ;;
    expired_token) say "O codigo expirou. Corre outra vez."; read -r -p "Enter"; exit 1 ;;
    access_denied) say "Autorizacao recusada."; read -r -p "Enter"; exit 1 ;;
  esac
done
[ -z "$TOKEN" ] && { say "Nao recebi autorizacao a tempo."; read -r -p "Enter"; exit 1; }
export GH_TOKEN="$TOKEN"
rm -f code.txt
say "Autorizado! A publicar..."

LOGIN=$(gh api user -q .login 2>>"$LOG")
say "Conta GitHub: $LOGIN"

git init -b main >>"$LOG" 2>&1 || git init >>"$LOG" 2>&1
git config user.name "$LOGIN"
git config user.email "${LOGIN}@users.noreply.github.com"
git add -A >>"$LOG" 2>&1
git commit -m "FPV Ninja Link 1.0 (macOS) - AGPL-3.0-or-later" >>"$LOG" 2>&1

if gh repo view "$LOGIN/fpv-ninja-link" >/dev/null 2>&1; then
  say "Repositorio ja existe, a ligar e enviar..."
  git remote remove origin 2>/dev/null
  git remote add origin "https://github.com/$LOGIN/fpv-ninja-link.git"
  git push -u origin main >>"$LOG" 2>&1
else
  gh repo create fpv-ninja-link --public --source=. --remote=origin --push \
     --description "FPV Ninja Link - DJI Goggles 3 no Mac (AGPL-3.0)" >>"$LOG" 2>&1
fi

say "A criar o Release 1.0 com o DMG..."
gh release create v1.0 "dist/FPV Ninja Link.dmg" \
   --title "FPV Ninja Link 1.0" \
   --notes "App macOS para usar os DJI Goggles 3 no Mac. Assinada e notarizada (abre sem avisos). Software livre AGPL-3.0." \
   >>"$LOG" 2>&1 || gh release upload v1.0 "dist/FPV Ninja Link.dmg" --clobber >>"$LOG" 2>&1

REPO_URL="https://github.com/$LOGIN/fpv-ninja-link"
echo "$REPO_URL/releases/latest" > git-url.txt
ASSET=$(gh release view v1.0 --json assets -q '.assets[0].url' 2>>"$LOG")
[ -n "$ASSET" ] && echo "$ASSET" >> git-url.txt
say "FEITO."
say "Repositorio: $REPO_URL"
say "Download (pagina): $REPO_URL/releases/latest"
[ -n "$ASSET" ] && say "Download direto: $ASSET"
unset GH_TOKEN
read -r -p "Enter"
