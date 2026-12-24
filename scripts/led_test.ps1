param([string]$json, [string]$name = "t")
# $json: {"values":{...},"vectors":{...},"frame":N,"view":[x,y,z,pitch,yaw]}  -> screenshot <WORK_DIR>\led_shots\<name>.png (+ .jpg preview)
$dir = "<WORK_DIR>\led_shots"; New-Item -ItemType Directory -Force $dir | Out-Null
$shot = "$dir\$name.png"
$o = $json | ConvertFrom-Json -AsHashtable
$o["shot"] = $shot
($o | ConvertTo-Json -Depth 5) | Set-Content -LiteralPath <WORK_DIR>\led_test.json -Encoding utf8NoBOM
& "$PSScriptRoot\run_py.ps1" -script <WORK_DIR>\led_test.py -log <WORK_DIR>\led_test.log -timeout 60 -stay
$t0 = Get-Date
while (-not (Test-Path -LiteralPath $shot) -and ((Get-Date) - $t0).TotalSeconds -lt 40) { Start-Sleep 1 }
Start-Sleep 2
if (Test-Path -LiteralPath $shot) { python -c "from PIL import Image; import sys; Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2], quality=85)" $shot "$dir\$name.jpg"; "saved $dir\$name.jpg" } else { "NO SHOT" }
