# _batch_status.ps1 —— 批量生产单次合并轮询（一次调用查完所有段，输出精简摘要）
# 用法: pwsh -File _batch_status.ps1 [-Segs "gc-2-02,gc-2-03"] [-Tail 3]
param(
    [string]$Segs = "gc-3-01,gc-3-02,gc-3-03,gc-3-04,gc-3-05,gc-4-01,gc-4-02,gc-4-03,gc-4-04,gc-4-05,gc-5-01,gc-5-02,gc-5-03,gc-5-04,gc-5-05",
    [int]$Tail = 2
)
$ErrorActionPreference = "SilentlyContinue"
$wd = "D:\qjcNetDiskDownload\deepseek-harness\project\103"
$now = Get-Date -Format "HH:mm:ss"
Write-Output "== 批量状态 $now =="

foreach ($s in ($Segs -split ",")) {
    $s = $s.Trim()
    $out = Join-Path $wd "runs\$s\out"
    $mp4 = Join-Path $out "final_$s.mp4"

    # 1) 成片体积 + 是否还在增长（间隔 3 秒采样，替代反复轮询）
    if (Test-Path $mp4) {
        $a = (Get-Item $mp4).Length
        Start-Sleep -Milliseconds 3000
        $b = (Get-Item $mp4).Length
        $mb = [math]::Round($b / 1MB, 1)
        $grow = "settled"
        if ($a -ne $b) { $grow = "GROWING" }
        $ts = (Get-Item $mp4).LastWriteTime.ToString("HH:mm")
        $size = "${mb}MB@$ts/$grow"
    } else {
        $size = "no-mp4"
    }

    # 2) 交付件齐备度（5 件）
    $need = @("final_$s.mp4", "final_$s.ass", "poster.jpg", "qa_sheet.jpg", "_manifest.json")
    $have = @($need | Where-Object { Test-Path (Join-Path $out $_) }).Count
    $frames = @(Get-ChildItem (Join-Path $out "$s-frame-0*.jpg")).Count

    # 3) 最近一行日志（produce2 优先）
    $log = Join-Path $wd "runs\$s\_produce2.log"
    if (-not (Test-Path $log)) { $log = Join-Path $wd "runs\$s\_produce1.log" }
    $last = ""
    if (Test-Path $log) {
        $lines = @(Get-Content $log -Tail 40 -Encoding utf8 | Where-Object { $_.Trim() })
        if ($lines.Count -gt 0) {
            $line = $lines[-1].Trim()
            $last = $line.Substring(0, [Math]::Min(58, $line.Length))
        }
    }

    Write-Output ("{0,-9} {1,-22} 件{2}/5 帧{3}  {4}" -f $s, $size, $have, $frames, $last)
}

# 4) 网盘归档核对（只列目录，一次调用）
Write-Output "== 网盘 B2 =="
$py = "D:\AI-Teaching-Assistant\OpenTutor\apps\api\.venv\Scripts\python.exe"
& $py -X utf8 "D:\baidu-sync\bdpan.py" ls "/apps/ss2archive/103/构成/B2" 2>&1 |
    Select-String -Pattern "gc-" | Select-Object -Last 12 |
    ForEach-Object { "  " + $_.Line.Trim().Substring(0, [Math]::Min(90, $_.Line.Trim().Length)) }