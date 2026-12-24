# Relaunch the luminess editor if it is not running, wait for it, and make sure the MCP server (port 8000) is up.
param([int]$timeoutSec = 420)
$exe = "<UE_ENGINE_DIR>\Engine\Binaries\Win64\UnrealEditor.exe"
$proj = "<UE_PROJECT_DIR>\luminess.uproject"
function Test-Mcp { try { $c = New-Object Net.Sockets.TcpClient; $c.Connect("127.0.0.1", 8000); $c.Close(); $true } catch { $false } }
Get-Process CrashReportClientEditor -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
$p = Get-Process UnrealEditor -ErrorAction SilentlyContinue
if (-not $p) { Start-Process $exe -ArgumentList "`"$proj`""; "editor launched" } else { "editor already running" }
$t0 = Get-Date
while (((Get-Date) - $t0).TotalSeconds -lt $timeoutSec) {
  Start-Sleep 5
  $p = Get-Process UnrealEditor -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like "*언리얼 에디터*" -or $_.MainWindowTitle -like "*Unreal Editor*" }
  if ($p) { break }
}
if (-not $p) { "editor window not found after $timeoutSec s"; exit 1 }
"editor window: $($p.MainWindowTitle) after $([int]((Get-Date) - $t0).TotalSeconds)s"
Start-Sleep 20
if (-not (Test-Mcp)) {
  & "$PSScriptRoot\ue_console.ps1" -cmd "ModelContextProtocol.StartServer"
  Start-Sleep 6
}
"mcp listening: $(Test-Mcp)"
