@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek - Tiny Knight
python -B Host\briefing.py
if errorlevel 1 pause
