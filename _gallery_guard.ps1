# 103 gallery public-access guard. Scheduled task: "103 Gallery Guard" (every 5 min).
# Public 199.68.217.229:8861 is proxied by a rainyun VPS to this machine's user-space
# tailscale node (100.74.238.39). That tailscaled needs the local CONNECT proxy on
# 127.0.0.1:8899; if the proxy dies the node goes offline and public HTTP hangs.
$ErrorActionPreference = "SilentlyContinue"
$root = "D:\qjcNetDiskDownload\deepseek-harness\project\103"
$dir  = Join-Path $root "runs\_tsuser4"
$sock = "\\.\pipe\tailscale-dsb4f"
$log  = Join-Path $dir "guard.log"

function Write-Log($msg) { "$(Get-Date -Format o) $msg" | Out-File -LiteralPath $log -Append -Encoding utf8 }
function Test-Listen($port) { [bool](Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) }

if (-not (Test-Listen 8899)) {
    Start-Process -FilePath "D:\ComfyUI_windows_portable\python_embeded\python.exe" -ArgumentList (Join-Path $root "_local_connect_proxy.py") -RedirectStandardOutput (Join-Path $dir "proxy.out.log") -RedirectStandardError (Join-Path $dir "proxy.err.log") -WindowStyle Hidden
    Write-Log "guard: 8899 down, restarted local CONNECT proxy"
    Start-Sleep -Seconds 8
}

$line = & "C:\Program Files\Tailscale\tailscale.exe" --socket=$sock status 2>$null | Select-Object -First 1
if (-not $line) {
    Write-Log "guard: cannot read user-space tailscale status"
} elseif ($line -match "offline") {
    Write-Log "guard: user-space node offline, restarting tailscaled stack"
    Get-CimInstance Win32_Process -Filter "Name='tailscaled.exe'" | Where-Object { $_.CommandLine -like "*tailscale-dsb4f*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
    Start-Sleep -Seconds 2
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $root "_start_tailscale_gallery.ps1") | Out-Null
    Write-Log "guard: reran _start_tailscale_gallery.ps1"
}

if (-not (Test-Listen 8861)) {
    Start-Process -FilePath "D:\ComfyUI_windows_portable\python_embeded\python.exe" -ArgumentList "-X", "utf8", (Join-Path $root "_serve_t1.py") -RedirectStandardOutput (Join-Path $root "_serve_8861.out.log") -RedirectStandardError (Join-Path $root "_serve_8861.err.log") -WindowStyle Hidden
    Write-Log "guard: 8861 down, restarted _serve_t1.py"
}
