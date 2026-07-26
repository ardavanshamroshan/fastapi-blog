#!/usr/bin/env python3
"""Export FastAPI OpenAPI schema (same source as /docs and /redoc)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.main import create_app

OUT = ROOT / 'docs' / 'openapi.json'
DEFAULT_SERVER = {
    'url': 'http://127.0.0.1:8000',
    'description': 'local',
}


def main() -> None:
    app = create_app()
    schema = app.openapi()
    servers = schema.setdefault('servers', [])
    if not any(s.get('url') == DEFAULT_SERVER['url'] for s in servers):
        servers.insert(0, DEFAULT_SERVER)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(schema, indent=2) + '\n', encoding='utf-8')
    paths = len(schema.get('paths', {}))
    print(f'Wrote {OUT.relative_to(ROOT)} ({paths} paths)')


if __name__ == '__main__':
    main()
