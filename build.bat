@echo off
SETLOCAL EnableDelayedExpansion

echo ===================================================
echo AutoTrace Analyzer - PyInstaller Build Automation
echo ===================================================

REM Ensure script runs from project root
cd /d "%~dp0"

REM Detect Python executable from virtual environment if present
if exist ".venv\Scripts\python.exe" (
    set "PYTHON_EXE=.venv\Scripts\python.exe"
) else (
    set "PYTHON_EXE=python"
)

echo Using Python executable: %PYTHON_EXE%

echo.
echo [1/3] Cleaning previous build artifacts...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo.
echo [2/3] Building Release (ONEDIR Windowed)...
%PYTHON_EXE% -m PyInstaller --noconfirm --clean --onedir --windowed ^
    --name "AutoTrace Analyzer" ^
    --icon "GUI/assets/app_icon.ico" ^
    --add-data "GUI;GUI" ^
    --add-data "src;src" ^
    --collect-all can ^
    --collect-all cantools ^
    --collect-all pandas ^
    --collect-all pyqtgraph ^
    --hidden-import openpyxl ^
    --hidden-import xlrd ^
    src/main.py

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Release build failed!
    exit /b %ERRORLEVEL%
)

echo.
echo [3/3] Building Debug (ONEDIR Console)...
%PYTHON_EXE% -m PyInstaller --noconfirm --clean --onedir --console ^
    --name "AutoTrace Analyzer Debug" ^
    --icon "GUI/assets/app_icon.ico" ^
    --add-data "GUI;GUI" ^
    --add-data "src;src" ^
    --collect-all can ^
    --collect-all cantools ^
    --collect-all pandas ^
    --collect-all pyqtgraph ^
    --hidden-import openpyxl ^
    --hidden-import xlrd ^
    src/main.py

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Debug build failed!
    exit /b %ERRORLEVEL%
)

echo.
echo ===================================================
echo BUILD SUCCESSFUL!
echo Release Executable: dist\AutoTrace Analyzer\AutoTrace Analyzer.exe
echo Debug Executable:   dist\AutoTrace Analyzer Debug\AutoTrace Analyzer Debug.exe
echo ===================================================

ENDLOCAL
