param([int]$frame, [string]$name, [string]$cmd = "")
# Scrub LS_stage to a frame in the editor and save a viewport screenshot to led_shots\vp_<name>.png
Set-Location $PSScriptRoot
$png = "$PSScriptRoot\led_shots\vp_$name.png"
if (Test-Path $png) { Remove-Item $png }
Set-Content -Path "$PSScriptRoot\shot_arg.txt" -Value "$frame $name $cmd" -Encoding ascii
& "$PSScriptRoot\run_py.ps1" -script shot.py -log shot.log -stay | Select-Object -Last 2
$t0 = Get-Date
while (-not (Test-Path $png) -and ((Get-Date) - $t0).TotalSeconds -lt 40) { Start-Sleep 1 }
Start-Sleep 2
if (Test-Path $png) { "saved $png" } else { "NO PNG" }
