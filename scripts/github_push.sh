#!/bin/bash
# Usage: bash scripts/github_push.sh YOUR_GITHUB_USERNAME YOUR_PAT
GITHUB_USER="${1}"
GITHUB_PAT="${2}"
REPO_NAME="ta-agent-system"
if [ -z "$GITHUB_USER" ] || [ -z "$GITHUB_PAT" ]; then
  echo "Usage: bash scripts/github_push.sh <username> <pat>"
  exit 1
fi
cd "$(dirname "$0")/.."
git init
git add .
git commit -m "Initial: 12-agent fractal TA system"
curl -s -X POST -H "Authorization: token ${GITHUB_PAT}" -H "Content-Type: application/json" \
  -d "{\"name\":\"${REPO_NAME}\",\"description\":\"Fractal TA Agent System\",\"private\":false}" \
  "https://api.github.com/user/repos"
git remote add origin "https://${GITHUB_USER}:${GITHUB_PAT}@github.com/${GITHUB_USER}/${REPO_NAME}.git"
git branch -M main
git push -u origin main
echo "Done: https://github.com/${GITHUB_USER}/${REPO_NAME}"
