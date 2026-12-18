#!/bin/bash
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
export GEMINI_MODEL="gemini-3.5-flash-lite"

GEMINI_API_KEY="$(security find-generic-password -a "$USER" -s NyayaFlow-Gemini -w 2>/dev/null || true)"

if [ -z "$GEMINI_API_KEY" ]; then
    read -s -p "Enter Gemini API Key (one-time setup): " GEMINI_API_KEY
    echo
    security add-generic-password -U -a "$USER" -s NyayaFlow-Gemini -w "$GEMINI_API_KEY"
fi

export GEMINI_API_KEY

if [ -x .venv/bin/python ] && .venv/bin/python -c "import flask, pymupdf, requests" 2>/dev/null; then
    exec .venv/bin/python app.py
fi

exec bash start.sh
