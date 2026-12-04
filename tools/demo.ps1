# Visible demo for a watcher: scripted play with sound. Run it by hand; hands off the keyboard and mouse while it plays.
# R17: the talk server starts before the demo and stops after it, so a live
# TALK answer can be reached. The game itself does not start the server.
Set-Location (Split-Path -Parent $PSScriptRoot)
$root = Split-Path -Parent $PSScriptRoot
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
    if ($ready) { Write-Host "talk bridge: http://127.0.0.1:$bridgePort" } else { Write-Host 'talk bridge did not answer; the demo still runs on recorded answers.' }
    $env:PP_DEMO = '1'
    & .\.venv\Scripts\python.exe tools\play_visible.py
} finally {
    Remove-Item Env:PP_DEMO -ErrorAction SilentlyContinue
    if ($null -ne $bridge) { Stop-Process -Id $bridge.Id -Force -ErrorAction SilentlyContinue }
}
