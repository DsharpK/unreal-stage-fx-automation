param([string]$cmd, [string]$shot = "")
# console command via OS click on Cmd field + clipboard paste; optional capture of viewport
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.Clipboard]::SetText($cmd)
& "$PSScriptRoot\click.ps1" -x 675 -y 2062 -wait 1 | Out-Null
[System.Windows.Forms.SendKeys]::SendWait("^a"); [System.Windows.Forms.SendKeys]::SendWait("^v"); Start-Sleep -Milliseconds 400
[System.Windows.Forms.SendKeys]::SendWait("{ENTER}"); Start-Sleep 5
if ($shot -ne "") {
  & "$PSScriptRoot\scr.ps1" -x 8 -y 205 -w 1990 -h 975 -scale 1.0 | Out-Null
  Copy-Item "$PSScriptRoot\scr.png" $shot -Force
  "saved $shot"
}
