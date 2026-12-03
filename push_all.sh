#!/bin/sh
# Publishes this project as the public GitHub repo FUTURE_DS_02
# Prerequisites: Git and GitHub CLI installed, then run once: gh auth login
# Usage (from inside this folder):  sh push_all.sh
set -e
[ -d .git ] || git init -q
git add .
git commit -qm "Task 2: analysis, charts and insights" || echo "Nothing new to commit"
git branch -M main
gh repo create FUTURE_DS_02 --public --source=. --push
echo "Done: published FUTURE_DS_02"
