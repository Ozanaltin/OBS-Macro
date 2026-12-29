@echo off
setlocal EnableExtensions DisableDelayedExpansion

:: Skip the launch if OBS is already running.
tasklist /FI "IMAGENAME eq obs64.exe" | find /I "obs64.exe" >nul
if not errorlevel 1 (
    echo OBS is already running.
    exit /b 0
)

:: Prefer native Program Files even when a 32-bit macro host calls this script.
set "APP_ROOT=%ProgramFiles%"
if defined ProgramW6432 set "APP_ROOT=%ProgramW6432%"

:: For a custom install, change only OBS_DIR to the folder containing obs64.exe.
set "OBS_DIR=%APP_ROOT%\obs-studio\bin\64bit"
if not exist "%OBS_DIR%\obs64.exe" (
    echo Cannot find "%OBS_DIR%\obs64.exe". Check OBS_DIR in StartOBS.bat. 1>&2
    exit /b 2
)

:: Clear the non-match status from find before checking the launch result.
ver >nul
start "" /D "%OBS_DIR%" "%OBS_DIR%\obs64.exe" --minimize-to-tray || exit /b 1
exit /b 0
