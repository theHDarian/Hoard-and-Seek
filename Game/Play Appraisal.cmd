@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek - Appraisal
set "lab=D:\SpaceProgram\Tools\ShieldLab\Scripts\python.exe"
if exist "%lab%" (
    "%lab%" -B Host\colours.py
) else (
    python -B Host\colours.py
)
if errorlevel 1 pause
