@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek - The Collector
python -B Host\interpret.py
if errorlevel 1 pause
