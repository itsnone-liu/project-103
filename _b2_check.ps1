# _b2_check.ps1 —— 渲染前三件套：v5 静态门禁 + 全时长冒烟 + 资产自检
# 用法: & .\_b2_check.ps1 -Seg gc-3-01 [-Step 0.5]
param(
    [Parameter(Mandatory = $true)][string]$Seg,
    [string]$Step = "0.5"
)
$wd = "D:\qjcNetDiskDownload\deepseek-harness\project\103"
$py = "D:\AI-Teaching-Assistant\OpenTutor\apps\api\.venv\Scripts\python.exe"
$html = Join-Path $wd "runs\$Seg\code\index.html"
if (-not (Test-Path $html)) { throw "缺 code/index.html：$html" }

"=== $Seg  v5 静态门禁 ==="
$g = & $py -X utf8 (Join-Path $wd "pipeline\tools\scan_gate_v5.py") $html 2>&1
$g | Select-Object -First 8

"=== $Seg  资产 ==="
$a = Join-Path $wd "runs\$Seg\code\assets"
if (Test-Path $a) {
    (Get-ChildItem $a -File | Measure-Object).Count.ToString() + " 个文件: " + ((Get-ChildItem $a -File | Select-Object -First 6 -ExpandProperty Name) -join ", ")
} else { "缺 assets 目录" }

"=== $Seg  冒烟扫描（step=$Step） ==="
Push-Location (Join-Path $wd "pipeline")
try {
    $s = & node "tools\smoke_scan.mjs" $html $Step 2>&1
    $s | Select-Object -First 10
} finally { Pop-Location }