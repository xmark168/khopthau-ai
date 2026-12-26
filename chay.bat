@echo off
rem Cai thu vien (lan dau) roi chay demo tai http://127.0.0.1:5178
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv || exit /b 1
.venv\Scripts\python -m pip install -q -r requirements.txt || exit /b 1
.venv\Scripts\python app.py
