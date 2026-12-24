param(
    [ValidateSet("esp32s2","esp32s3","both")]
    [string]$Target = "both",
    [switch]$Clean
)
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$wsRoot = Split-Path (Split-Path $here -Parent) -Parent
$dianRoot = Join-Path $wsRoot "嵌入式开发\点点"
$logsDir = Join-Path $here "logs"
$tmpDir = Join-Path $here "_tmp"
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

    $targets = if ($Target -eq "both") { @("esp32s2","esp32s3") } else { @($Target) }

    foreach ($t in $targets) {
        $short = if ($t -eq "esp32s2") { "s2" } else { "s3" }
        $buildHost = Join-Path $here "_build_$short"
        if ($Clean -and (Test-Path $buildHost)) { Remove-Item -Recurse -Force $buildHost }
        $buildDir = "${aRoot}_build_$short"
        $sdkDefaults = "${aDrive}:/firmware/sdkconfig.defaults.$short"
        $sdkOut = "${aDrive}:/_build_$short/sdkconfig"
        New-Item -ItemType Directory -Force -Path $buildHost | Out-Null

        $ErrorActionPreference = "Continue"
        & "$env:IDF_PYTHON_ENV_PATH/Scripts/cmake.exe" `
            -S "${aDrive}:/firmware" `
            -B $buildDir `
            -G Ninja `
            -DESP_PLATFORM=1 `
            "-DIDF_TARGET=$t" `
            "-DSDKCONFIG=$sdkOut" `
            "-DSDKCONFIG_DEFAULTS=$sdkDefaults" `
            "-DPYTHON=$env:IDF_PYTHON_ENV_PATH/Scripts/python.exe" `
            -DPYTHON_DEPS_CHECKED=1 2>&1 | Tee-Object (Join-Path $logsDir "configure-$short.log")
        if ($LASTEXITCODE -ne 0) {
            Set-Content (Join-Path $logsDir "build-$short-exit.txt") $LASTEXITCODE
            exit $LASTEXITCODE
        }

        & "$env:IDF_PYTHON_ENV_PATH/Scripts/cmake.exe" --build $buildDir --parallel 12 2>&1 | Tee-Object (Join-Path $logsDir "build-$short.log")
        $rc = $LASTEXITCODE
        Set-Content (Join-Path $logsDir "build-$short-exit.txt") $rc
        if ($rc -ne 0) { exit $rc }

        $artDir = Join-Path $here "artifacts\$t"
        New-Item -ItemType Directory -Force -Path $artDir | Out-Null
        Copy-Item -Force (Join-Path $buildHost "bootloader\bootloader.bin") (Join-Path $artDir "bootloader.bin")
        Copy-Item -Force (Join-Path $buildHost "partition_table\partition-table.bin") (Join-Path $artDir "partition-table.bin")
        Copy-Item -Force (Join-Path $buildHost "crab_face_link_a78.bin") (Join-Path $artDir "crab_face_link_a78.bin")
        Copy-Item -Force (Join-Path $buildHost "flasher_args.json") (Join-Path $artDir "flasher_args.json")
        Write-Host "BUILD_OK target=$t artifacts=$artDir"
    }
    exit 0
} finally {
    & subst "${tDrive}:" /D | Out-Null
    & subst "${aDrive}:" /D | Out-Null
}
