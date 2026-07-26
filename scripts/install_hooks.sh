#!/usr/bin/env bash
# Point this repo at .githooks/ (Bruno OpenAPI sync on commit/push).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if ! git rev-parse --git-dir >/dev/null 2>&1; then
  echo "Skip hooks: not a git repo"
  exit 0
fi

chmod +x scripts/sync_bruno.sh .githooks/pre-commit .githooks/pre-push
git config core.hooksPath .githooks
echo "Installed git hooks → .githooks (pre-commit + pre-push)"
echo "Manual sync: npm run docs:bruno"
