param([string]$cmd)
# Bring the Unreal Editor main window to the foreground and run a console command (backtick -> paste -> Enter)
Add-Type @'
using System; using System.Runtime.InteropServices;
public class U32 {
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
 [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
 [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
}
'@
Add-Type -AssemblyName System.Windows.Forms
$p = Get-Process UnrealEditor | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $p) { "no editor window"; exit 1 }
$h = $p.MainWindowHandle
if ([U32]::IsIconic($h)) { [U32]::ShowWindow($h, 9) | Out-Null }
[U32]::keybd_event(0x12,0,0,[UIntPtr]::Zero); [U32]::keybd_event(0x12,0,2,[UIntPtr]::Zero)
[U32]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 800
$ok = $false
for ($i = 0; $i -lt 5 -and -not $ok; $i++) {
  $ok = ([U32]::GetForegroundWindow() -eq $h)
  if (-not $ok) {
    [U32]::keybd_event(0x12,0,0,[UIntPtr]::Zero); [U32]::keybd_event(0x12,0,2,[UIntPtr]::Zero)
    [U32]::SetForegroundWindow($h) | Out-Null; Start-Sleep -Milliseconds 700
  }
}
"foreground ok: $ok"
if (-not $ok) { "NOT SENT (editor not in foreground)"; exit 1 }
$set = $false; for ($i = 0; $i -lt 8 -and -not $set; $i++) { try { [System.Windows.Forms.Clipboard]::SetText($cmd); $set = ([System.Windows.Forms.Clipboard]::GetText() -eq $cmd) } catch { Start-Sleep -Milliseconds 300 } }
if (-not $set) { "NOT SENT (clipboard busy)"; exit 1 }
# click the Cmd box in the status bar (backtick toggles focus, so it fails every other time)
& "$PSScriptRoot\click.ps1" -x 675 -y 2062 -wait 1 | Out-Null
if ([U32]::GetForegroundWindow() -ne $h) { "NOT SENT (focus lost after click)"; exit 1 }
[System.Windows.Forms.SendKeys]::SendWait('^a'); Start-Sleep -Milliseconds 100
[System.Windows.Forms.SendKeys]::SendWait('^v'); Start-Sleep -Milliseconds 400
[System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
"sent"
