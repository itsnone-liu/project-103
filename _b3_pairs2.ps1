$ErrorActionPreference = "Continue"
$WD = "D:\qjcNetDiskDownload\deepseek-harness\project\103"
$PY = "D:\AI-Teaching-Assistant\OpenTutor\apps\api\.venv\Scripts\python.exe"
$segs = @(
  "gc-6-03","gc-6-04","gc-6-05","gc-7-01","gc-7-02","gc-7-03",
  "gc-7-04","gc-7-05","gc-8-01","gc-8-02","gc-8-03","gc-8-04","gc-8-05",
  "gc-1-03","gc-3-01","gc-4-02","gc-2-04","gc-4-03","gc-5-02"
)

function Start-Seg($seg, $round) {
  $log = "$WD\runs\$seg\_produce$round.log"
  $err = "$WD\runs\$seg\_produce$round.err.log"
  $args = @('-X','utf8','_run_produce.py',"runs/$seg",
            '--topic',"runs/$seg/topic-$seg.md",
            '--model','opus','--effort','high',
            '--profile','profiles/gc.profile.yaml','--title',$seg,
            '--stage','final')
  return Start-Process $PY -ArgumentList $args -WorkingDirectory $WD -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput $log -RedirectStandardError $err
}

$i = 0
while ($i -lt $segs.Count) {
  $pair = @($segs[$i])
  if ($i + 1 -lt $segs.Count) { $pair += $segs[$i + 1] }
  $procs = @()
  foreach ($s in $pair) {
    $fr = "$WD\runs\$s\out\frames"
    if (Test-Path $fr) { Remove-Item $fr -Recurse -Force -ErrorAction SilentlyContinue }
    $p = Start-Seg $s 13
    $procs += $p
    Write-Output ("LAUNCH {0} PID {1} {2}" -f $s, $p.Id, (Get-Date).ToString("HH:mm:ss"))
  }
  foreach ($p in $procs) { $p.WaitForExit() }
  foreach ($p in $procs) {
    Write-Output ("EXIT PID {0} code={1} {2}" -f $p.Id, $p.ExitCode, (Get-Date).ToString("HH:mm:ss"))
  }
  foreach ($s in $pair) {
    $f = "$WD\runs\$s\out\final_$s.mp4"
    $ok = if (Test-Path $f) { (Get-Item $f).LastWriteTime.ToString("HH:mm:ss") } else { "MISSING" }
    Write-Output ("DONE {0} final={1}" -f $s, $ok)
  }
  $i += 2
}
Write-Output "PAIRS2 DONE"