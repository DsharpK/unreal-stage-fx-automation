param([string]$out="<WORK_DIR>\scr.png",[int]$x=0,[int]$y=0,[int]$w=0,[int]$h=0,[double]$scale=0.5)
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type @'
using System; using System.Runtime.InteropServices;
public class W32b { [DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); }
'@
[W32b]::SetProcessDPIAware() | Out-Null
$b = [System.Windows.Forms.SystemInformation]::VirtualScreen
if ($w -eq 0) { $w = $b.Width; $h = $b.Height }
$bmp = New-Object System.Drawing.Bitmap $w, $h
$g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($x, $y, 0, 0, $bmp.Size)
$small = New-Object System.Drawing.Bitmap $bmp, ([int]($w*$scale)), ([int]($h*$scale))
$small.Save($out)
"saved $out"
