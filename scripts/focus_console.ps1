Add-Type @'
using System; using System.Runtime.InteropServices;
public class F32 {
 [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L,T,R,B; }
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
 [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
 [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint dx,uint dy,uint d,UIntPtr e);
}
'@
[F32]::SetProcessDPIAware() | Out-Null
$p = Get-Process WindowsTerminal -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $p) { "no terminal window"; exit }
$h = $p.MainWindowHandle
if ([F32]::IsIconic($h)) { [F32]::ShowWindow($h, 9) | Out-Null }
# ALT tap lets SetForegroundWindow succeed from a background process
[F32]::keybd_event(0x12,0,0,[UIntPtr]::Zero); [F32]::keybd_event(0x12,0,2,[UIntPtr]::Zero)
[F32]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 400
$r = New-Object F32+RECT; [F32]::GetWindowRect($h, [ref]$r) | Out-Null
# click an empty part of the title bar (right of the tabs, left of the caption buttons)
$x = $r.R - 420; $y = $r.T + 24
[F32]::SetCursorPos($x,$y) | Out-Null; Start-Sleep -Milliseconds 200
[F32]::mouse_event(2,0,0,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 60; [F32]::mouse_event(4,0,0,0,[UIntPtr]::Zero)
"console focused: rect=$($r.L),$($r.T),$($r.R),$($r.B) click=$x,$y title='$($p.MainWindowTitle)'"
