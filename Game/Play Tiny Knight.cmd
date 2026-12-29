@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek - Tiny Knight
set "lab=D:\SpaceProgram\Tools\ShieldLab\Scripts\python.exe"
if exist "%lab%" (
    "%lab%" -B Host\colours.py --knight
) else (
    python -B Host\colours.py --knight
)
if errorlevel 1 pause
