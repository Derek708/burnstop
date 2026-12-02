$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$PythonLauncher = Get-Command py -ErrorAction SilentlyContinue

if (-not $PythonLauncher) {
    throw "No se encontró Python. Instala Python 3.12 desde python.org y vuelve a intentarlo."
}

Set-Location $ProjectRoot
& py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Write-Host ""
Write-Host "Burnstop está preparado." -ForegroundColor Green
Write-Host "Para abrirlo ejecuta: .\.venv\Scripts\python.exe main.py"
