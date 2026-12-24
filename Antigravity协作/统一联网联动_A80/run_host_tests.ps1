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
    $inc1 = "crab_core"
    $inc2 = "..\双板表情联动_A78\firmware\main"
    $inc4 = "..\音效系统\v1.1_PCM对齐"
    Remove-Item -Force -ErrorAction SilentlyContinue "_tmp/test_a80_unified.exe"
    & $zig cc -std=c11 -Wall -Wextra -Werror -DCL_ENABLE_TEST_WAIT=0 -I $inc2 -c "..\双板表情联动_A78\firmware\main\crab_link.c" -o "_tmp/crab_link.o"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & $zig c++ -std=c++17 -Wall -Wextra -Werror -I $inc1 -I $inc2 -I $inc4 "host/test_a80_unified.cc" "_tmp/crab_link.o" -o "_tmp/test_a80_unified.exe"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & ".\_tmp\test_a80_unified.exe" 2>&1 | Tee-Object "logs\host-a80-test.log"
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
