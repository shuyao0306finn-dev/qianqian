param(
    [ValidateSet("all","a81-s3","a80-s3","a78-s2","a77-s3-recover","v31-s2-recover")]
    [string]$Target = "all",
    [string]$Port = "",
    [switch]$Execute
)
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$wsRoot = Split-Path (Split-Path $here -Parent) -Parent
$py = Join-Path $wsRoot "嵌入式开发\点点\.tools\pio-venv\Scripts\python.exe"
$tool = Join-Path $here "a80_flash_tool.py"

$argsList = @($tool, "--target", $Target)
if ($Port) { $argsList += @("--port", $Port) }
if ($Execute) { $argsList += "--execute" }

& $py @argsList
exit $LASTEXITCODE
