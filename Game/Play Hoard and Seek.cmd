@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek
echo Opening the PICO emulator and the local controls...
python -B Host\play.py --start
if errorlevel 1 pause
endlocal
