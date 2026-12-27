@echo off
cd /d "%~dp0"
"D:\SpaceProgram\Tools\ShieldLab\Scripts\python.exe" -B ShieldLab.py
if errorlevel 1 pause
