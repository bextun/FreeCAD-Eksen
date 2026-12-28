# Opens the setup, photographs its window and closes it again.   setup_window.ps1 SETUP PICTURE
param($setup, $picture)
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class W {
  public struct R { public int l, t, r, b; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr w, out R r);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr w);
}
'@
[W]::SetProcessDPIAware() | Out-Null
$p = Start-Process $setup -PassThru
for ($i = 0; $i -lt 60 -and $p.MainWindowHandle -eq 0; $i++) { Start-Sleep -Milliseconds 250; $p.Refresh() }
Start-Sleep 2
$r = New-Object W+R
[W]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
[W]::GetWindowRect($p.MainWindowHandle, [ref]$r) | Out-Null
"the window '$($p.MainWindowTitle)': $($r.r - $r.l) x $($r.b - $r.t)"
Start-Sleep -Milliseconds 500
$b = New-Object Drawing.Bitmap ($r.r - $r.l + 40), ($r.b - $r.t + 40)
$g = [Drawing.Graphics]::FromImage($b)
$g.CopyFromScreen($r.l - 20, $r.t - 20, 0, 0, $b.Size)
$b.Save((Join-Path $PWD $picture))
$p.CloseMainWindow() | Out-Null
if (-not $p.WaitForExit(5000)) { $p.Kill() }
