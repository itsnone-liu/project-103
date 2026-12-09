$ErrorActionPreference = "Continue"
$wd = "D:\qjcNetDiskDownload\deepseek-harness\project\103"
$segs = @(
  "gc-6-03", "gc-8-04",
  "gc-6-01", "gc-6-02",
  "gc-6-04", "gc-6-05",
  "gc-7-01", "gc-7-02",
  "gc-7-03", "gc-7-04",
  "gc-7-05", "gc-8-01",
  "gc-8-02", "gc-8-03",
  "gc-8-05"
)
$i = 0
$running = @()
while ($i -lt $segs.Count -or $running.Count -gt 0) {
    while ($running.Count -lt 2 -and $i -lt $segs.Count) {
        $s = $segs[$i]; $i++
        $line = & "$wd\_b1_launch.ps1" -Seg $s -Round 10 -Stage final
        Write-Output ("LAUNCH " + $s + " :: " + $line)
        $running += [pscustomobject]@{ Seg = $s }
    }
    Start-Sleep -Seconds 30
    $still = @()
    foreach ($r in $running) {
        $log = Join-Path $wd ("runs\" + $r.Seg + "\_produce10.log")
        $tail = Get-Content $log -Encoding UTF8 -Tail 4 -ErrorAction SilentlyContinue
        $joined = ($tail -join " ")
        if ($joined -match "final_gc" -and $joined -match "subs=yes") {
            Write-Output ("DONE " + $r.Seg + " :: " + $joined.Substring(0, [Math]::Min(180, $joined.Length)))
        }
        else {
            $still += $r
        }
    }
    $running = $still
}
Write-Output "ALL RENDERS FINISHED"