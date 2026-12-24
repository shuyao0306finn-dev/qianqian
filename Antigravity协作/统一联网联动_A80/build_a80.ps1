param([switch]$Clean, [string]$OutSubdir = "esp32s3_unified")
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$wsRoot = Split-Path (Split-Path $here -Parent) -Parent
$dianRoot = Join-Path $wsRoot "嵌入式开发\点点"
$logsDir = Join-Path $here "logs"
$tmpDir = Join-Path $here "_tmp"
$buildHostDir = Join-Path $here "_build"
if ($Clean -and (Test-Path $buildHostDir)) { Remove-Item -Recurse -Force $buildHostDir }
New-Item -ItemType Directory -Force -Path $logsDir, $tmpDir | Out-Null

$free = @("Q","R","S","T","U","V","W","X","Y","Z") | Where-Object { -not (Test-Path "${_}:\") }
if ($free.Count -lt 2) { throw "Need two free subst drive letters" }
$aDrive = $free[0]
$tDrive = $free[1]

& subst "${aDrive}:" $here
if ($LASTEXITCODE -ne 0) { throw "subst ${aDrive}: failed" }
& subst "${tDrive}:" $dianRoot
if ($LASTEXITCODE -ne 0) {
    & subst "${aDrive}:" /D
    throw "subst ${tDrive}: failed"
}

try {
    $aRoot = "${aDrive}:\"
    $tRoot = "${tDrive}:\"
    $env:IDF_TOOLS_PATH = "${tRoot}.tools/idf-tools"
    $env:IDF_PATH = "${tRoot}.tools/esp-idf-5.5.4"
    $env:IDF_PYTHON_ENV_PATH = "${tRoot}.tools/idf-venv"
    $env:IDF_COMPONENT_CACHE_PATH = "${tRoot}.tools/idf-component-cache"
    $env:PIP_CACHE_DIR = "${tRoot}.tools/pip-cache"
    $env:PYTHONUTF8 = "1"
    $env:PYTHONUNBUFFERED = "1"
    $env:TEMP = "${aRoot}_tmp"
    $env:TMP = $env:TEMP
    $compiler = "${tRoot}.tools/idf-tools/tools/xtensa-esp-elf/esp-14.2.0_20260121/xtensa-esp-elf/bin"
    $ulp = "${tRoot}.tools/idf-tools/tools/esp32ulp-elf/2.38_20240113/esp32ulp-elf/bin"
    $env:PATH = "$env:IDF_PYTHON_ENV_PATH/Scripts;$compiler;$ulp;$env:IDF_PATH/tools;$env:PATH"

    $buildDir = "${aRoot}_build"
    $ErrorActionPreference = "Continue"

    & "$env:IDF_PYTHON_ENV_PATH/Scripts/cmake.exe" `
        -S "${aDrive}:/source" `
        -B $buildDir `
        -G Ninja `
        -DESP_PLATFORM=1 `
        -DIDF_TARGET=esp32s3 `
        "-DPYTHON=$env:IDF_PYTHON_ENV_PATH/Scripts/python.exe" `
        -DPYTHON_DEPS_CHECKED=1 `
        -DCRAB_LOCAL_AUDIO_TEST=OFF 2>&1 | Tee-Object (Join-Path $logsDir "a80-configure.log")
    if ($LASTEXITCODE -ne 0) {
        Set-Content (Join-Path $logsDir "a80-build-exit.txt") $LASTEXITCODE
        exit $LASTEXITCODE
    }

    & "$env:IDF_PYTHON_ENV_PATH/Scripts/python.exe" (Join-Path $here "normalize_build_paths.py") "${aDrive}:/source" $buildDir
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & "$env:IDF_PYTHON_ENV_PATH/Scripts/cmake.exe" --build $buildDir --parallel 12 2>&1 | Tee-Object (Join-Path $logsDir "a80-build.log")
    $rc = $LASTEXITCODE
    Set-Content (Join-Path $logsDir "a80-build-exit.txt") $rc
    if ($rc -ne 0) { exit $rc }

    $artDir = Join-Path $here ("artifacts\" + $OutSubdir)
    New-Item -ItemType Directory -Force -Path $artDir | Out-Null
    Copy-Item -Force (Join-Path $buildHostDir "bootloader\bootloader.bin") (Join-Path $artDir "bootloader.bin")
    Copy-Item -Force (Join-Path $buildHostDir "partition_table\partition-table.bin") (Join-Path $artDir "partition-table.bin")
    Copy-Item -Force (Join-Path $buildHostDir "ota_data_initial.bin") (Join-Path $artDir "ota_data_initial.bin")
    Copy-Item -Force (Join-Path $buildHostDir "xiaozhi.bin") (Join-Path $artDir "xiaozhi.bin")
    if (Test-Path (Join-Path $buildHostDir "generated_assets.bin")) {
        Copy-Item -Force (Join-Path $buildHostDir "generated_assets.bin") (Join-Path $artDir "generated_assets.bin")
    }
    Copy-Item -Force (Join-Path $buildHostDir "flasher_args.json") (Join-Path $artDir "flasher_args.json")
    Write-Host "A80_BUILD_OK artifacts=$artDir"
    exit 0
} finally {
    & subst "${tDrive}:" /D | Out-Null
    & subst "${aDrive}:" /D | Out-Null
}
