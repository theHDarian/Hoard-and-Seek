@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek - Interpretation
set "lab=D:\SpaceProgram\Tools\ShieldLab\Scripts\python.exe"
if exist "%lab%" (
    "%lab%" -B Host\colours.py --interpretation
) else (
    python -B Host\colours.py --interpretation
)
if errorlevel 1 pause
