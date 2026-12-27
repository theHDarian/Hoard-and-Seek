@echo off
setlocal
cd /d "%~dp0Room"
title Hoard and Seek - Guest practice - cameras off
dotnet build --nologo -v:q
if errorlevel 1 goto :failed
echo Start Play PICO Duel after the two local addresses appear.
echo Guest browser only: http://127.0.0.1:38497/
echo Ctrl+C ends all practice rooms. No tunnel is started.
dotnet bin\Debug\net10.0\Council.dll --practice --vision
if not errorlevel 1 exit /b 0
:failed
echo Check .NET 10 and close any other Hoard room host first.
pause
