@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek - Royal Commission
set "lab=D:\SpaceProgram\Tools\ShieldLab\Scripts\python.exe"
if exist "%lab%" (
    "%lab%" -B Host\colours.py --royal
) else (
    python -B Host\colours.py --royal
)
if errorlevel 1 pause
