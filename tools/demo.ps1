# Visible demo for a watcher: scripted play with sound. Run it by hand; hands off the keyboard and mouse while it plays.
Set-Location (Split-Path -Parent $PSScriptRoot)
$env:PP_DEMO = '1'
try { & .\.venv\Scripts\python.exe tools\play_visible.py } finally { Remove-Item Env:PP_DEMO -ErrorAction SilentlyContinue }
