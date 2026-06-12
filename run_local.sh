#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$APP_DIR"

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"
PYTHON_BIN="${PYTHON_BIN:-python3}"

if [ ! -d ".venv" ]; then
    echo "Creating Python virtual environment..."
    "$PYTHON_BIN" -m venv .venv
fi

echo "Installing required Python packages..."
.venv/bin/python -m pip install -r requirements.txt

echo "Applying Django database migrations..."
.venv/bin/python manage.py migrate --noinput

echo "Starting Log Analysis by Shubham at http://${HOST}:${PORT}/"
exec .venv/bin/python manage.py runserver "${HOST}:${PORT}" --noreload
