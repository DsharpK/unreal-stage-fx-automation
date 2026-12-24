param([int[]]$frames, [string]$sheet = "sheet.jpg", [int]$cols = 3, [string]$prefix = "f", [switch]$wide)
# Scrub the open sequence to each frame, capture from the (approximate) show camera, build a contact sheet
$names = @()
foreach ($f in $frames) {
  $n = "{0}{1:D4}" -f $prefix, $f
  $j = if ($wide) { '{"nomc":true,"frame":' + $f + ',"view":[-53.3,1498.5,711.9,-26.4,-86.8]}' } else { '{"nomc":true,"showcam":true,"frame":' + $f + '}' }
  $r = & "$PSScriptRoot\led_test.ps1" -json $j -name $n | Select-Object -Last 1
  if ($r -notlike 'saved*') { "frame $f : $r" }
  $names += $n
}
Remove-Item Env:CROP -ErrorAction SilentlyContinue
python "$PSScriptRoot\sheet.py" $sheet $cols @names
