$ErrorActionPreference = "Continue"
$WD = "D:\qjcNetDiskDownload\deepseek-harness\project\103"
$segs = @("gc-6-01","gc-6-02","gc-6-03","gc-6-04","gc-6-05","gc-7-01","gc-7-02","gc-7-03","gc-7-04","gc-7-05","gc-8-01","gc-8-02","gc-8-03","gc-8-04","gc-8-05","gc-1-03","gc-3-01","gc-4-02","gc-5-03","gc-2-04","gc-4-03","gc-5-02")
$i = 0
while ($i -lt $segs.Count) {
  $batch = @($segs[$i])
  if ($i + 1 -lt $segs.Count) { $batch += $segs[$i + 1] }
  $map = @{}
  foreach ($s in $batch) {
    $html = "$WD\runs\$s\code\index.html"
    $map[$s] = Start-Job -ScriptBlock {
      param($p, $h)
      Set-Location $p
      (& node tools\smoke_scan.mjs $h 2>&1 | Out-String)
    } -ArgumentList "$WD\pipeline", $html
  }
  foreach ($s in $batch) {
    $r = Receive-Job -Job $map[$s] -Wait
    $line = ($r -split "`n" | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1)
    Write-Output ("{0} :: {1}" -f $s, $line.Trim())
    Remove-Job $map[$s] -Force
  }
  $i += 2
}
Write-Output "SMOKE DONE"
