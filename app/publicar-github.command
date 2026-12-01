#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
REPO_NAME="fpv-ninja-link"
DMG="dist/FPV Ninja Link.dmg"
echo "== Publicar a FPV Ninja Link no GitHub =="
echo
command -v gh >/dev/null 2>&1 || { echo "A instalar o GitHub CLI..."; brew install gh || { echo "Instala o gh e corre outra vez."; read -r -p Enter; exit 1; }; }
gh auth status >/dev/null 2>&1 || { echo ">> Vais fazer login no GitHub (abre o browser). Escolhe HTTPS."; gh auth login; }
[ -f "$DMG" ] || { echo "Falta o $DMG. Corre primeiro o assinar-notarizar."; read -r -p Enter; exit 1; }

[ -d .git ] || git init -b main
git add -A
git -c user.name="Tiago Duro" -c user.email="$(gh api user --jq .email 2>/dev/null || echo tiago@local)" commit -m "FPV Ninja Link — porta para macOS" >/dev/null 2>&1 || git commit -m "atualizacao" >/dev/null 2>&1 || true

if ! git remote get-url origin >/dev/null 2>&1; then
  gh repo create "$REPO_NAME" --public --source=. --remote=origin --push --description "FPV Ninja Link — DJI Goggles 3 no Mac (porta macOS do Shramko Goggles Link, AGPL)" || { echo "Falhou criar o repo."; read -r -p Enter; exit 1; }
else
  git push -u origin main
fi

USER=$(gh api user --jq .login)
gh release view v1.0 >/dev/null 2>&1 \
  && gh release upload v1.0 "$DMG" --clobber \
  || gh release create v1.0 "$DMG" --title "FPV Ninja Link 1.0" --notes "Primeira versão. Mac Apple Silicon + DJI Goggles 3. Assinada e notarizada."

echo
echo "PUBLICADO."
echo "Repositorio:  https://github.com/$USER/$REPO_NAME"
echo "Download:     https://github.com/$USER/$REPO_NAME/releases/latest"
echo
echo ">>> Copia o link de Download e manda ao Claude, para ele acertar a pagina. <<<"
read -r -p "Enter para fechar."
