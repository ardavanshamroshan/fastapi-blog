#!/usr/bin/env node
/**
 * Patch regenerated Bruno collection for local auth DX.
 * Converter overwrites files each sync — keep patches here, not in .bru by hand.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const brunoDir = path.join(root, 'bruno');

const collectionBru = `meta {
  name: Blog
}

auth {
  mode: bearer
}

auth:bearer {
  token: {{token}}
}
`;

const localEnv = `vars {
  baseUrl: http://127.0.0.1:8000
  token:
  username:
  password:
}
`;

fs.writeFileSync(path.join(brunoDir, 'collection.bru'), collectionBru);
fs.mkdirSync(path.join(brunoDir, 'environments'), { recursive: true });
fs.writeFileSync(path.join(brunoDir, 'environments', 'local.bru'), localEnv);

// Prefer collection bearer inherit over per-request oauth2 from OpenAPI.
function walk(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walk(full);
      continue;
    }
    if (!entry.name.endsWith('.bru') || entry.name === 'folder.bru') continue;
    let text = fs.readFileSync(full, 'utf8');
    if (!text.includes('auth: oauth2') && !text.includes('auth:oauth2')) continue;
    text = text.replace(/^\s*auth:\s*oauth2\s*$/m, '  auth: inherit');
    text = text.replace(/\nauth:oauth2 \{[\s\S]*?\n\}\n?/m, '\n');
    fs.writeFileSync(full, text);
  }
}

walk(path.join(brunoDir, 'api'));

// Bruno OpenAPI Sync offline copy (same schema as /docs + /redoc).
const specDir = path.join(brunoDir, 'resources', 'spec');
fs.mkdirSync(specDir, { recursive: true });
fs.copyFileSync(
  path.join(root, 'docs', 'openapi.json'),
  path.join(specDir, 'openapi.json'),
);

console.log('Postprocessed Bruno collection (bearer {{token}})');
