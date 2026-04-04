#!/bin/bash
echo "⚡ SurakshaPay Phase 2 — Starting server..."
cd "$(dirname "$0")/backend"
pip install -r ../requirements.txt -q
python app.py
