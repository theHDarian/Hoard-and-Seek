@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek - PICO room controls
python -B Host\duel.py --start
if errorlevel 1 pause
