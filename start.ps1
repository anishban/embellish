# Starts the complete local application from the repository root.
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$backend = Join-Path $root 'backend'
$frontend = Join-Path $root 'frontend'

if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw 'Python 3 is required and must be on PATH.' }
# Newly installed applications are not visible to an already-open PowerShell.
# Use the standard Node.js installation directly before checking for npm.
$nodeDirectory = 'C:\Program Files\nodejs'
if (Test-Path (Join-Path $nodeDirectory 'npm.cmd')) {
    $env:Path = "$nodeDirectory;$env:Path"
}
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { throw 'Node.js (including npm) is required. Install Node.js LTS, then run this command again.' }

if (-not (Test-Path (Join-Path $backend '.venv\Scripts\python.exe'))) {
    python -m venv (Join-Path $backend '.venv')
}
$backendPython = Join-Path $backend '.venv\Scripts\python.exe'
& $backendPython -m ensurepip --upgrade
& $backendPython -m pip install -r (Join-Path $backend 'requirements.txt')
if (-not (Test-Path (Join-Path $backend '.env'))) { Copy-Item (Join-Path $backend '.env.example') (Join-Path $backend '.env') }
Push-Location $backend
& $backendPython -m flask --app app db upgrade
& $backendPython seed.py
Pop-Location

if (-not (Test-Path (Join-Path $frontend 'node_modules'))) {
    Push-Location $frontend
    npm install
    Pop-Location
}

$backendCommand = "Set-Location '$backend'; & '$backendPython' app.py"
$frontendCommand = "Set-Location '$frontend'; npm run dev -- --host 127.0.0.1"
Start-Process powershell -ArgumentList '-NoExit', '-Command', $backendCommand
Start-Process powershell -ArgumentList '-NoExit', '-Command', $frontendCommand
Write-Host 'Backend:  http://127.0.0.1:5000'
Write-Host 'Frontend: http://127.0.0.1:5173'
Write-Host 'Two terminals were opened. Close them to stop the application.'
