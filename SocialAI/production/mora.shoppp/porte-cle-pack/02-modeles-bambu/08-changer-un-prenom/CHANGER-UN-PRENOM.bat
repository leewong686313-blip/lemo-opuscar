@echo off
chcp 65001 >nul
cd /d "%~dp0"
py -m pip install -q -r ..\_moteur\requirements.txt
py changer_prenom.py
pause
