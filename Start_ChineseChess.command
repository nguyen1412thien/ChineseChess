#!/bin/bash
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

PORT="${PORT:-8765}"
URL="http://localhost:${PORT}/?mode=ai"

if lsof -iTCP:"$PORT" -sTCP:LISTEN -t >/dev/null 2>&1; then
  echo "Server Co Tuong dang chay tai $URL"
  open "$URL"
  exit 0
fi

echo "Dang khoi dong Server Co Tuong tai $URL ..."
(sleep 1 && open "$URL") &
exec python3 "$DIR/server/server.py"
