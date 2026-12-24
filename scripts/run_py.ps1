param([string]$script, [string]$log, [int]$timeout = 120, [switch]$stay)
# Run a python file in the Unreal editor console and wait for its log file.
# Afterwards the terminal is brought back to the front (the editor keeps drawing the viewport, and the GPU keeps
# running, for as long as it is the foreground window). Pass -stay only when the editor must remain in front
# (screenshots still being written, a render in progress) and run focus_console.ps1 yourself when that is over.
if ($log) { if (Test-Path -LiteralPath $log) { Remove-Item -LiteralPath $log } }
& "$PSScriptRoot\ue_console.ps1" -cmd ('py "' + ($script -replace '\\','/') + '"')
if ($log) {
  $t0 = Get-Date
  while (-not (Test-Path -LiteralPath $log) -and ((Get-Date) - $t0).TotalSeconds -lt $timeout) { Start-Sleep 1 }
  Start-Sleep 1
  if (Test-Path -LiteralPath $log) { Get-Content -LiteralPath $log -Encoding UTF8 } else { "NO LOG after $timeout s" }
}
if (-not $stay) { & "$PSScriptRoot\focus_console.ps1" }
