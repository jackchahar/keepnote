@echo off
REM Build standalone KeepNote Windows executable (.exe) using PyInstaller
setlocal enabledelayedexpansion

set "SCRIPT_DIR=%~dp0"
if "%SCRIPT_DIR:~-1%"=="\" set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"
for %%I in ("%SCRIPT_DIR%\..\..") do set "ROOT_DIR=%%~fI"

if "%PYTHON%"=="" set "PYTHON=python"

echo Using Python: %PYTHON%
%PYTHON% --version
if errorlevel 1 (
    echo ERROR: Python 3 executable not found.
    exit /b 1
)

%PYTHON% -m PyInstaller --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: PyInstaller is not installed. Run: %PYTHON% -m pip install pyinstaller
    exit /b 1
)

if not exist "%ROOT_DIR%\dist" mkdir "%ROOT_DIR%\dist"
if not exist "%ROOT_DIR%\build" mkdir "%ROOT_DIR%\build"

echo Building keepnote.exe...
%PYTHON% -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --distpath "%ROOT_DIR%\dist" ^
    --workpath "%ROOT_DIR%\build\pyinstaller" ^
    "%SCRIPT_DIR%\keepnote.spec"

if errorlevel 1 (
    echo ERROR: PyInstaller build failed.
    exit /b 1
)

echo Successfully built: "%ROOT_DIR%\dist\keepnote.exe"
endlocal
