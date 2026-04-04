@echo off
echo Starting SurakshaPay Phase 2...
cd /d "%~dp0backend"
pip install -r ..\requirements.txt -q
python app.py
