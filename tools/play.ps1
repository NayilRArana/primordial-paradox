# play.ps1: play the installed build, no rebuild (R17).
# Starts the talk server, then the installed game in output\PrimordialParadox,
# then stops the server when the game closes. The game itself does not start
# the server; the launch scripts do. Run by hand when Nayil wants to play.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$gameDir = Join-Path $root 'output\PrimordialParadox'
$exe = Join-Path $gameDir 'PrimordialParadox.exe'
$win = Join-Path $gameDir 'data.win'
if (-not (Test-Path $exe)) { Write-Host "installed build not found: $exe"; exit 1 }
if (-not (Test-Path $win)) { Write-Host "data.win not found: $win"; exit 1 }
$running = Get-Process -Name 'PrimordialParadox' -ErrorAction SilentlyContinue
if ($null -ne $running) { Write-Host 'PrimordialParadox is already running; close it first.'; exit 1 }
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { $python = 'python' }
$bridgeScript = Join-Path $root 'tools\ai_bridge.py'
$bridgePort = 8791
if (-not [string]::IsNullOrWhiteSpace($env:PP_BRIDGE_PORT)) {
    $parsed = 0
    if ([int]::TryParse($env:PP_BRIDGE_PORT, [ref]$parsed) -and $parsed -gt 0) { $bridgePort = $parsed }
}
$bridge = $null
try {
    $bridge = Start-Process -FilePath $python -ArgumentList @($bridgeScript, '--serve', '--port', "$bridgePort") `
        -WorkingDirectory $root -WindowStyle Hidden -PassThru
    $ready = $false
    $deadline = (Get-Date).AddSeconds(20)
    while ((Get-Date) -lt $deadline) {
        $client = New-Object System.Net.Sockets.TcpClient
        try {
            $connect = $client.ConnectAsync('127.0.0.1', $bridgePort)
            if ($connect.Wait(400) -and $client.Connected) { $ready = $true; break }
        } catch {
        } finally {
            $client.Close()
        }
        if ($bridge.HasExited) { break }
        Start-Sleep -Milliseconds 250
    }
    if ($ready) { Write-Host "talk bridge: http://127.0.0.1:$bridgePort" } else { Write-Host 'talk bridge did not answer; the game still runs on recorded answers.' }
    $game = Start-Process -FilePath $exe -ArgumentList @('-game', $win) -WorkingDirectory $gameDir -PassThru
    $game.WaitForExit()
} finally {
    if ($null -ne $bridge) { Stop-Process -Id $bridge.Id -Force -ErrorAction SilentlyContinue }
}
exit 0
