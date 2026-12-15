# Construye dist\GrafosDeLibros.exe (un solo archivo, sin consola).
# Uso: .\construir_exe.ps1   (desde esta carpeta, con el entorno .venv ya creado)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    python -m venv .venv
    & $py -m pip install -r requirements.txt pyinstaller
}
& $py -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name GrafosDeLibros `
    --add-data "grafolibros\plantilla.html;grafolibros" `
    --collect-submodules anthropic `
    lanzador.py
Write-Host "Listo: $(Join-Path $PSScriptRoot 'dist\GrafosDeLibros.exe')"
