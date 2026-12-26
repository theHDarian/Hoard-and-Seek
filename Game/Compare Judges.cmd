@echo off
setlocal
cd /d "%~dp0"
title Hoard and Seek - Judge comparison
dotnet build Tests\Checks.csproj --nologo -v:q
if errorlevel 1 goto :failed
python -B Host\compare.py
if errorlevel 1 goto :failed
exit /b 0
:failed
echo Check Vision.md for the local setup.
pause
exit /b 1
