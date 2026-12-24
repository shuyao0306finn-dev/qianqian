$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$wsRoot = Split-Path (Split-Path $here -Parent) -Parent
$dianRoot = Join-Path $wsRoot "嵌入式开发\点点"
$tmpDir = Join-Path $here "_tmp"
$logsDir = Join-Path $here "logs"
New-Item -ItemType Directory -Force -Path $tmpDir, $logsDir | Out-Null

$zig = Join-Path $dianRoot ".tools\zig-host-0.14.1\zig-x86_64-windows-0.14.1\zig.exe"
$env:TEMP = $tmpDir
$env:TMP = $tmpDir
$env:LOCALAPPDATA = $tmpDir
$env:ZIG_GLOBAL_CACHE_DIR = Join-Path $tmpDir "zig-global-cache"
$env:ZIG_LOCAL_CACHE_DIR = Join-Path $tmpDir "zig-local-cache"

Push-Location $here
try {
    & $zig cc -std=c11 -Wall -Wextra -Werror -DCL_ENABLE_TEST_WAIT=0 -c "firmware/main/crab_link.c" -o "_tmp/crab_link.o"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & $zig c++ -std=c++17 -Wall -Wextra -Werror "host/test_dual_board.cc" "_tmp/crab_link.o" -o "_tmp/test_dual_board.exe"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & ".\_tmp\test_dual_board.exe" 2>&1 | Tee-Object "logs\host-test.log"
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
