@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek - Council Laboratory
set "lab=D:\SpaceProgram\Tools\ShieldLab\Scripts\python.exe"
if not exist "%lab%" (
    echo The Shield Lab Python environment with Pillow is required.
    pause
    exit /b 1
)
"%lab%" -B Host\council_lab.py %*
if errorlevel 1 pause
