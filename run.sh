#!/usr/bin/env bash
cd "$(dirname "$0")"
pip install flask >/dev/null 2>&1
(sleep 2 && (xdg-open http://127.0.0.1:5000 || open http://127.0.0.1:5000) >/dev/null 2>&1) &
python3 app.py
