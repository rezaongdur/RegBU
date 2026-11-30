@echo off
title DocGen Bisnis Pro
if not exist venv (
    echo Membuat virtual environment...
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)
start http://127.0.0.1:5000
python app.py
pause
