# 配图栅格化脚本：SVG → PNG 1600px（Edge headless，每文件独立 user-data-dir）
# 用法: pwsh -File rasterize.ps1 <svgDir> <pngDir> [pattern]
param(
    [string]$SvgDir = 'D:\AI-Teaching-Assistant\output\计算机辅助设计\_figures\svg',
    [string]$PngDir = 'D:\AI-Teaching-Assistant\output\计算机辅助设计\_figures\png',
    [string]$Pattern = '*.svg'
)
$edge = @('C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','C:\Program Files\Microsoft\Edge\Application\msedge.exe') | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $edge) { Write-Error 'msedge.exe 未找到'; exit 1 }
New-Item -ItemType Directory -Force -Path $PngDir | Out-Null
$tmpRoot = Join-Path $env:TEMP 'dsh_edge_profiles'
$files = Get-ChildItem -Path $SvgDir -Filter $Pattern | Sort-Object Name
$i = 0; $ok = 0; $fail = @()
foreach ($f in $files) {
    $i++
    $name = [System.IO.Path]::GetFileNameWithoutExtension($f.Name)
    $outPng = Join-Path $PngDir "$name.png"
    $prof = Join-Path $tmpRoot "prof_$name"
    if (Test-Path $prof) { Remove-Item $prof -Recurse -Force -ErrorAction SilentlyContinue }
    $uri = 'file:///' + ($f.FullName.Replace('\','/'))
    $p = Start-Process -FilePath $edge -ArgumentList @(
        '--headless=new','--disable-gpu',"--screenshot=$outPng",'--window-size=1600,1000',
        '--hide-scrollbars',"--user-data-dir=$prof",$uri) -Wait -PassThru
    if ((Test-Path $outPng) -and ($p.ExitCode -eq 0)) {
        $sz = (Get-Item $outPng).Length
        Write-Host ("[{0}/{1}] {2}.png  {3} KB" -f $i, $files.Count, $name, [math]::Round($sz/1KB))
        $ok++
    } else { $fail += $f.Name; Write-Host ("[{0}/{1}] {2}  失败" -f $i, $files.Count, $f.Name) -ForegroundColor Red }
}
Write-Host "---- 完成: $ok/$($files.Count) 成功 ----"
if ($fail.Count -gt 0) { Write-Host ('失败: ' + ($fail -join ', ')) -ForegroundColor Red }
