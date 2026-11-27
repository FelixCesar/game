$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class NullShellIcon {
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
  public struct Info { public uint cbSize; public IntPtr hIcon; public int index; public int resource;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst=260)] public string path; }
  [DllImport("shell32.dll")] public static extern int SHGetStockIconInfo(uint id,uint flags,ref Info info);
  [DllImport("user32.dll")] public static extern bool DestroyIcon(IntPtr icon);
}
'@
$icons = @{}
$applications = @{notepad='notepad.exe'; word='WINWORD.EXE'; excel='EXCEL.EXE'; chrome='chrome.exe'; spotify='Spotify.exe'; whatsapp='WhatsApp.exe'}
foreach ($name in $applications.Keys) {
    $exe = $applications[$name]
    $candidates = @()
    foreach ($hive in @('HKEY_CURRENT_USER','HKEY_LOCAL_MACHINE')) {
        try {
            $key = Get-Item -LiteralPath "Registry::$hive\Software\Microsoft\Windows\CurrentVersion\App Paths\$exe"
            $candidates += $key.GetValue('')
        } catch {}
    }
    if ($name -eq 'notepad') { $candidates += "$env:WINDIR\System32\notepad.exe" }
    if ($name -eq 'spotify') { $candidates += "$env:APPDATA\Spotify\Spotify.exe" }
    if ($name -eq 'whatsapp') { $candidates += "$env:LOCALAPPDATA\WhatsApp\WhatsApp.exe" }
    foreach ($path in $candidates) {
        if ($path) { $path = $path.Trim().Trim('"') }
        if ($path -notmatch '^[A-Za-z]:\\') { continue }
        if (-not $path -or -not (Test-Path -LiteralPath $path -PathType Leaf)) { continue }
        $icon = $null; $bitmap = $null; $stream = $null
        try {
            $icon = [System.Drawing.Icon]::ExtractAssociatedIcon($path)
            $bitmap = $icon.ToBitmap()
            $stream = New-Object System.IO.MemoryStream
            $bitmap.Save($stream, [System.Drawing.Imaging.ImageFormat]::Png)
            $icons[$name] = [Convert]::ToBase64String($stream.ToArray())
        } catch {} finally {
            if ($stream) { $stream.Dispose() }; if ($bitmap) { $bitmap.Dispose() }; if ($icon) { $icon.Dispose() }
        }
        if ($icons.ContainsKey($name)) { break }
    }
}
$info = New-Object NullShellIcon+Info
$info.cbSize = [Runtime.InteropServices.Marshal]::SizeOf($info)
if ([NullShellIcon]::SHGetStockIconInfo(31, 256, [ref]$info) -eq 0) {
    $icon = $null; $bitmap = $null; $stream = $null
    try {
        $icon = [System.Drawing.Icon]::FromHandle($info.hIcon).Clone()
        $bitmap = $icon.ToBitmap(); $stream = New-Object System.IO.MemoryStream
        $bitmap.Save($stream,[System.Drawing.Imaging.ImageFormat]::Png)
        $icons['recycle_bin'] = [Convert]::ToBase64String($stream.ToArray())
    } finally {
        if ($stream) { $stream.Dispose() }; if ($bitmap) { $bitmap.Dispose() }; if ($icon) { $icon.Dispose() }
        [void][NullShellIcon]::DestroyIcon($info.hIcon)
    }
}
$icons | ConvertTo-Json -Compress
