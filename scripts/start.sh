#!/usr/bin/env sh
set -e
cd "$(dirname "$0")/.."
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8080}"
exec uvicorn app.main:app --host "$HOST" --port "$PORT"
