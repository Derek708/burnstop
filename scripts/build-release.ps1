$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

if (-not (Test-Path .\.venv\Scripts\python.exe)) {
    & powershell -ExecutionPolicy Bypass -File .\scripts\install-dev.ps1
}

& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe .\scripts\generate-icon.py
& .\.venv\Scripts\pyinstaller.exe --clean --noconfirm Burnstop.spec

Write-Host ""
Write-Host "Compilación terminada: dist\Burnstop.exe" -ForegroundColor Green
