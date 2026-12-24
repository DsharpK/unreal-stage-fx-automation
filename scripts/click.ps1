param([int]$x,[int]$y,[string]$button="left",[int]$wait=1)
Add-Type @'
using System; using System.Runtime.InteropServices;
public class M32b {
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint dx,uint dy,uint d,UIntPtr e);
 public static void Click(int x,int y,bool right){ SetCursorPos(x,y); System.Threading.Thread.Sleep(250); uint d=right?8u:2u; uint u=right?16u:4u; mouse_event(d,0,0,0,UIntPtr.Zero); System.Threading.Thread.Sleep(70); mouse_event(u,0,0,0,UIntPtr.Zero); }
}
'@
[M32b]::SetProcessDPIAware() | Out-Null
[M32b]::Click($x,$y,($button -eq "right"))
Start-Sleep -Seconds $wait
"clicked $x,$y $button"
