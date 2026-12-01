param([string]$Pattern = 'fig-1-*.svg')
$ErrorActionPreference = 'Stop'
# 配图自动校验器: 用法 pwsh -File check_figs.ps1 <pattern 如 fig-1-*.svg>
$SvgDir = 'D:\AI-Teaching-Assistant\output\计算机辅助设计\_figures\svg'
$ALLOWED = @('#FFFFFF','#F1F6F4','#E4EFEC','#D7E7E3','#AFCBC6','#8AA3A0','#5B7370','#3D5450','#253736','#0E7C6B','#C0392B')
$BRANDS = @('CAD','Photoshop','SketchUp','Revit','AutoCAD','3ds Max','Lumion','Enscape','V-Ray','Illustrator','Corona','Blender')
$files = Get-ChildItem -Path $SvgDir -Filter $Pattern | Sort-Object Name
$bad = 0
foreach ($f in $files) {
    $raw = [System.IO.File]::ReadAllText($f.FullName, [System.Text.UTF8Encoding]::new($false))
    $probs = @()
    try { [xml]$x = $raw } catch { $probs += 'XML解析失败' }
    $m = [regex]::Match($f.BaseName, '^fig-(\d+)-(\d+)$')
    if (-not $m.Success) { $probs += '文件名不合规' }
    $figId = $f.BaseName
    $clsChar = ''
    if ($raw -match 'fig-\d+-\d+ · ([ABCF])类') { $clsChar = $Matches[1] } else { $probs += '缺角标' }
    if ($clsChar -eq 'C' -and -not $raw.Contains('模拟图版，非实拍')) { $probs += 'C类缺声明' }
    $colors = [regex]::Matches($raw, '#[0-9A-Fa-f]{6}') | ForEach-Object { $_.Value.ToUpper() } | Sort-Object -Unique
    foreach ($c in $colors) { if ($c -notin $ALLOWED) { $probs += ('非法色:' + $c) } }
    foreach ($b in $BRANDS) { if ($raw -match ('\b' + [regex]::Escape($b) + '\b')) { $probs += ('品牌名:' + $b) } }
    if ($raw.Contains('<image') -or $raw.Contains('<script')) { $probs += '含位图或脚本' }
    $lines = ($raw -split "`n").Count
    if ($lines -gt 120) { $probs += ('行数' + $lines) }
    if (-not $raw.Contains('viewBox="0 0 1600 1000"')) { $probs += 'viewBox错' }
    if (-not $raw.Contains('font-family')) { $probs += '缺font-family' }
    if ($probs.Count -eq 0) {
        Write-Host ($f.BaseName + '  OK  行数 ' + $lines + '  类 ' + $clsChar)
    } else {
        $bad++
        Write-Host ($f.BaseName + '  问题: ' + ($probs -join '; ')) -ForegroundColor Red
    }
}
Write-Host ('---- 校验 ' + $files.Count + ' 幅，问题 ' + $bad + ' 幅 ----')
