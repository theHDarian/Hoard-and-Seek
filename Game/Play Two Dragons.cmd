@echo off
setlocal
cd /d "%~dp0Room"
title Hoard and Seek - Private room
dotnet build --nologo -v:q
if errorlevel 1 goto :failed
echo Open http://127.0.0.1:38496 in your browser when ready.
echo Keep this window open. Press Ctrl+C here to end all rooms.
dotnet bin\Debug\net10.0\Council.dll --vision
if not errorlevel 1 exit /b 0
:failed
echo Check the .NET 10 SDK and whether the room is already running.
pause
