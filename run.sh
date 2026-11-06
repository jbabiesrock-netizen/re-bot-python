#!/usr/bin/env bash
# Simple runner for macOS / Linux
set -e
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  echo "Creating virtualenv..."
  python3 -m venv .venv
fi

source .venv/bin/activate

if [ ! -f .venv/.deps_installed ]; then
  echo "Installing dependencies..."
  pip install -U pip
  pip install -e .
  touch .venv/.deps_installed
fi

if [ ! -f .env ]; then
  echo "No .env found — copying from .env.example"
  cp .env.example .env
  echo "Edit .env (especially POLYGON_RPC_URL) then re-run."
  exit 1
fi

exec python -m rebot.main
