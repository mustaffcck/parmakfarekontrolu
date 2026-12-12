@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Hava Faresi
set "PY="
for %%V in (3.13 3.12 3.11 3.10) do if not defined PY (py -%%V -c "" >nul 2>nul && set "PY=py -%%V")
if not defined PY (python -c "" >nul 2>nul && set "PY=python")
if not defined PY (
    echo Python bulunamadi. https://www.python.org/downloads/ adresinden kurun.
    pause
    exit /b 1
)
%PY% -c "import cv2, mediapipe" >nul 2>nul || %PY% -m pip install -r requirements.txt
%PY% hava_faresi.py
if errorlevel 1 pause
