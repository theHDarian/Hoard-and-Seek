@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek - Appraisal
python -B Host\colours.py
if errorlevel 1 pause
