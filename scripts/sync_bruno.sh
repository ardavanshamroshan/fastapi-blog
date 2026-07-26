#!/usr/bin/env bash
# Sync Bruno collection from FastAPI OpenAPI (/docs, /redoc, /openapi.json source).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> Export OpenAPI"
uv run python scripts/export_openapi.py

echo "==> Convert → Bruno"
rm -rf bruno
npx --yes openapi-to-bruno ./docs/openapi.json ./bruno --force

echo "==> Postprocess"
node scripts/postprocess_bruno.mjs

echo "==> Done: docs/openapi.json + bruno/"
