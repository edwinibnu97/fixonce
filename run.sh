#!/bin/bash
# FixOnce: start Meko (if not running), seed the datapack, serve the app.
set -e
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"
if ! meko status 2>/dev/null | grep -q "is running"; then
  echo "Starting Meko..."
  meko start >/dev/null 2>&1 || true
  sleep 3
fi
if [ ! -f fixonce/datapack.json ]; then
  echo "Seeding Meko datapack..."
  PYTHONPATH=. .venv/bin/python -m fixonce.seed
fi
echo "Serving FixOnce on http://127.0.0.1:8899"
PYTHONPATH=. .venv/bin/python -m fixonce.app
