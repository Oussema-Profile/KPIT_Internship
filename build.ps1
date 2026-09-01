Write-Host "===================================================" -ForegroundColor Cyan
Write-Host "AutoTrace Analyzer - PyInstaller PowerShell Build" -ForegroundColor Cyan
Write-Host "===================================================" -ForegroundColor Cyan

$ProjectRoot = $PSScriptRoot
Set-Location $ProjectRoot

$PythonExe = "python"
if (Test-Path ".venv\Scripts\python.exe") {
    $PythonExe = ".venv\Scripts\python.exe"
}

Write-Host "Using Python Executable: $PythonExe" -ForegroundColor Yellow

Write-Host "`n[1/3] Cleaning previous build artifacts..." -ForegroundColor Yellow
if (Test-Path "build") { Remove-Item -Recurse -Force "build" }
if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" }

Write-Host "`n[2/3] Building Release Executable (--onedir --windowed)..." -ForegroundColor Green
& $PythonExe -m PyInstaller --noconfirm --clean --onedir --windowed `
    --name "AutoTrace Analyzer" `
    --icon "GUI/assets/app_icon.ico" `
    --add-data "GUI;GUI" `
    --add-data "src;src" `
    --collect-all can `
    --collect-all cantools `
    --collect-all pandas `
    --collect-all pyqtgraph `
    --hidden-import openpyxl `
    --hidden-import xlrd `
    src/main.py

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n[ERROR] Release build failed!" -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host "`n[3/3] Building Debug Executable (--onedir --console)..." -ForegroundColor Green
& $PythonExe -m PyInstaller --noconfirm --clean --onedir --console `
    --name "AutoTrace Analyzer Debug" `
    --icon "GUI/assets/app_icon.ico" `
    --add-data "GUI;GUI" `
    --add-data "src;src" `
    --collect-all can `
    --collect-all cantools `
    --collect-all pandas `
    --collect-all pyqtgraph `
    --hidden-import openpyxl `
    --hidden-import xlrd `
    src/main.py

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n[ERROR] Debug build failed!" -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host "`n===================================================" -ForegroundColor Cyan
Write-Host "BUILD SUCCESSFUL!" -ForegroundColor Green
Write-Host "Release Executable: dist\AutoTrace Analyzer\AutoTrace Analyzer.exe" -ForegroundColor White
Write-Host "Debug Executable:   dist\AutoTrace Analyzer Debug\AutoTrace Analyzer Debug.exe" -ForegroundColor White
Write-Host "===================================================" -ForegroundColor Cyan
