param([string]$out, [string]$frame = "0589")
# Short test render with CustomRenderGraph_test; saves one frame as JPG to $out
$root = "<UE_PROJECT_DIR>\Saved\MovieRenders"
Remove-Item <WORK_DIR>\mrq_render.log -ErrorAction SilentlyContinue
$before = (Get-ChildItem $root -Directory -Filter "_test_*").Name
& <WORK_DIR>\ue_console.ps1 -cmd 'py "<WORK_DIR>/mrq_test.py"'
$t0 = Get-Date
do {
  Start-Sleep 4
  $d = Get-ChildItem $root -Directory -Filter "_test_*" | Where-Object { $before -notcontains $_.Name } | Select-Object -Last 1
  $m = if ($d) { Get-ChildItem $d.FullName -Filter *.mp4 } else { $null }
} until (($m -and $m.Length -gt 0) -or ((Get-Date) - $t0).TotalSeconds -gt 120)
Get-Content <WORK_DIR>\mrq_render.log
if ($d) {
  $d.FullName
  python -c "from PIL import Image; import sys; Image.open(sys.argv[1]+'\\LS_stage.Layer1.'+sys.argv[3]+'.bmp').resize((1280,720)).save(sys.argv[2],quality=88)" $d.FullName $out $frame
}
"editor alive: $([bool](Get-Process UnrealEditor -ErrorAction SilentlyContinue))"
