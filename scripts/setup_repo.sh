#!/usr/bin/env bash
# Initialisiert das lokale Git-Repo und legt ein privates GitHub-Repo an.
# Benutzung:  ./scripts/setup_repo.sh <RepoName> [public|private]
# Voraussetzung: git + GitHub CLI (gh), einmalig `gh auth login`.
set -euo pipefail

NAME="${1:?Bitte Repo-Namen angeben, z. B. ./scripts/setup_repo.sh MeinProgramm}"
VIS="${2:-private}"

command -v git >/dev/null || { echo "git fehlt"; exit 1; }
command -v gh  >/dev/null || { echo "GitHub CLI fehlt: https://cli.github.com"; exit 1; }
gh auth status >/dev/null 2>&1 || { echo "Bitte zuerst: gh auth login"; exit 1; }

# Sicherheitscheck: keine Secrets im ersten Commit
if ls .env 2>/dev/null | grep -q .; then
  grep -q '^\.env$' .gitignore || { echo ".env ist nicht ignoriert – Abbruch"; exit 1; }
fi

[ -d .git ] || git init -b main
git add -A
git commit -m "chore: import from chat" || echo "Nichts zu committen."

if git remote get-url origin >/dev/null 2>&1; then
  git push -u origin main
else
  gh repo create "$NAME" --"$VIS" --source=. --remote=origin --push
fi

echo "Fertig: $(gh repo view --json url -q .url)"
