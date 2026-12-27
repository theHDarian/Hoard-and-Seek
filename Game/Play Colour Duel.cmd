@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek - Classic Appraisal
python -B Host\duel.py --start --classic
if errorlevel 1 pause
