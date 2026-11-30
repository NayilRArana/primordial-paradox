<#
  build_web.ps1: one command that builds HEAD into D:\Remote-Inbox\pp-web\<short commit>\ and points
  D:\Remote-Inbox\pp-web\latest at it, for the OperaGX (WebAssembly) target.

  This file is a thin wrapper. The pipeline itself lives in tools\build_web.py, so the same logic can run from
  a shell that is not PowerShell (the manager's build-on-commit hook runs it that way) and can be checked by
  hand. Everything it does is described at the top of tools\build_web.py: memory gate, idle gate, discovery,
  "-- OperaGX Package --packagetype=OperaGXPackage_Zip", verify the package folder, copy game\datafiles beside
  index.html, strip the GX.games wrapper (tools\postprocess_web.py), publish locally.

  Usage, from anywhere:
      powershell -NoProfile -ExecutionPolicy Bypass -File "D:\AI Agent Automations\Shared\projects\primordial-paradox\tools\build_web.ps1"

  Flags (passed straight through to build_web.py):
      -SkipChecks   build even when free commit memory is under 3 GB (a human at the keyboard accepts it)
      -NoIdle       build without the idle gate (idle_check.py refuses while a desktop automation runs)
      -NoPublish    build and verify in TEMP only, do not touch D:\Remote-Inbox\pp-web
      -Keep         reuse the previous scratch build folder instead of replacing it

  Exit codes come from build_web.py: 0 built and published, 1 no project or no commit, 2 no runtime/Igor/licence
  folder, 3 Igor failed or the package folder is incomplete, 5 memory under 3 GB, 6 idle gate refused,
  7 the postprocess refused (the wrapper template changed).
#>

[CmdletBinding()]
param(
    [switch]$SkipChecks,
    [switch]$NoIdle,
    [switch]$NoPublish,
    [switch]$Keep
)

$ErrorActionPreference = 'Stop'
$root   = Split-Path -Parent $PSScriptRoot
$engine = Join-Path $PSScriptRoot 'build_web.py'

if (-not (Test-Path $engine)) {
    Write-Host "P: the build engine is missing: $engine"
    exit 1
}

# Prefer the project venv (it is the interpreter the tools were developed against), then PATH.
$python = $null
$venv = Join-Path $root '.venv\Scripts\python.exe'
if (Test-Path $venv) {
    $python = $venv
} else {
    foreach ($candidate in @('python', 'py')) {
        $found = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($null -ne $found) { $python = $found.Source; break }
    }
}
if ($null -eq $python) {
    Write-Host 'P: no Python on PATH and no .venv\Scripts\python.exe; install Python or run the venv python by hand.'
    exit 2
}

$argvList = @()
if ($SkipChecks) { $argvList += '--skip-checks' }
if ($NoIdle)     { $argvList += '--skip-idle' }
if ($NoPublish)  { $argvList += '--no-publish' }
if ($Keep)       { $argvList += '--keep' }

Write-Host "P: python $python"
Write-Host "P: engine $engine"
& $python $engine @argvList
exit $LASTEXITCODE
