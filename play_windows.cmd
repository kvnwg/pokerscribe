@echo off
rem The play table on a Windows PC: sets up what is missing, then opens the table (docs/PLAY_TABLE.md).
rem Windows starts no PowerShell script by itself, so this one does it.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\play\windows.ps1" %*
if errorlevel 1 pause
