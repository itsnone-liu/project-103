# _b1_launch.ps1 —— 103 批量生产统一启动器（单一出口，禁止手写 Start-Process）
# 纪律：模型固定 opus（llmapi.pro 中转 claude-opus-5-5），绝不落 glm_coding（GLM 5h 配额另用）。
# 用法: & .\_b1_launch.ps1 -Seg gc-2-05 [-Round 1]
param(
    [Parameter(Mandatory = $true)][string]$Seg,
    [int]$Round = 1,
    [string]$Model = "opus",
    [string]$Effort = "high",
    [string]$Stage = ""
)
$ErrorActionPreference = "Stop"
$wd = "D:\qjcNetDiskDownload\deepseek-harness\project\103"
$py = "D:\AI-Teaching-Assistant\OpenTutor\apps\api\.venv\Scripts\python.exe"

if ($Model -ne "opus") {
    throw "批量生产模型锁定 opus；glm 会吃 GLM Coding 5h 配额，禁止用于生产。"
}
$topic = Join-Path $wd "runs\$Seg\topic-$Seg.md"
if (-not (Test-Path $topic)) { throw "缺 topic：$topic" }

$log = Join-Path $wd "runs\$Seg\_produce$Round.log"
$err = Join-Path $wd "runs\$Seg\_produce$Round.err.log"
$argList = @(
    '-X', 'utf8', '_run_produce.py', "runs/$Seg",
    '--topic', "runs/$Seg/topic-$Seg.md",
    '--model', $Model, '--effort', $Effort,
    '--profile', 'profiles/gc.profile.yaml', '--title', $Seg
)
if ($Stage -ne "") { $argList += @('--stage', $Stage) }
$p = Start-Process $py -ArgumentList $argList -WorkingDirectory $wd -WindowStyle Hidden -PassThru `
  -RedirectStandardOutput $log -RedirectStandardError $err

"$Seg #$Round PID $($p.Id) $(Get-Date -Format HH:mm:ss)  model=$Model effort=$Effort stage=$(if ($Stage -eq '') { 'full' } else { $Stage })"