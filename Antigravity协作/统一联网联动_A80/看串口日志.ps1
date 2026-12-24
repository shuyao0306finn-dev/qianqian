param(
    [string]$Port = "COM7",
    [int]$Seconds = 60
)
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$wsRoot = Split-Path (Split-Path $here -Parent) -Parent
$py = Join-Path $wsRoot "嵌入式开发\点点\.tools\pio-venv\Scripts\python.exe"
& $py (Join-Path $here "a80_serial_watch.py") --port $Port --seconds $Seconds
exit $LASTEXITCODE
