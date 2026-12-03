@echo off
REM Double-clic ou : socialai AUDIT | PRODUCTION | RAPPORT | CALENDRIER | MONETISATION | NOUVEAU_COMPTE | CONTROLE_QUALITE | SYNCHRONISATION
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0socialai.ps1" %*
