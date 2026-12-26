#!/usr/bin/env sh
# Cài thư viện (lần đầu) rồi chạy demo tại http://127.0.0.1:5178
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/python -m pip install -q -r requirements.txt
exec .venv/bin/python app.py
