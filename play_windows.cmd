@echo off
rem The play table on a Windows PC: sets up what is missing, then opens the table (docs/PLAY_TABLE.md).
rem Windows starts no PowerShell script by itself, so this one does it.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\play\windows.ps1" %*
rem After an error a double-clicked window would close before anybody has read it. A line typed with options needs no
rem pause, and there it does harm: it swallows the first letter of the next line that somebody pastes.
if not %errorlevel%==0 (
  if "%~1"=="" pause
  exit /b 1
)
