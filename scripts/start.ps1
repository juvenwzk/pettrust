# 宠信 PetTrust 一键启动脚本（由根目录 一键启动.bat 调用）
# 兼容 Windows PowerShell 5.1 与 PowerShell 7
#   PETTRUST_PORT        可选：强制使用指定端口
#   PETTRUST_NO_BROWSER  可选：设置为 1 时不自动打开浏览器（调试用）

$ErrorActionPreference = 'Continue'
$Root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $Root
try { $Host.UI.RawUI.WindowTitle = '宠信 PetTrust 官网 · 一键启动' } catch { }

$Backend = Join-Path $Root 'backend'

function Fail([string]$Message) {
    Write-Host ''
    Write-Host ('[错误] ' + $Message) -ForegroundColor Red
    Write-Host ''
    exit 1
}

Write-Host '=========================================================='
Write-Host '   宠信 PetTrust  宠物托运官网   一键启动'
Write-Host '   前端页面 + Python 后端（FastAPI + SQLite）'
Write-Host '=========================================================='
Write-Host ''

if (-not (Test-Path -LiteralPath (Join-Path $Backend 'app.py'))) {
    Fail '没找到 backend\app.py，请确认本文件与 backend 文件夹在同一层。'
}

# ---------- 1/3 检查 Python ----------
$script:PyExe = $null

function Invoke-Py {
    param([string[]]$PyArgs)
    $out = & $script:PyExe @PyArgs 2>$null
    return @{ Code = $LASTEXITCODE; Out = $out }
}

foreach ($cand in @('python', 'py')) {
    $probe = & $cand -c 'import sys' 2>$null
    if ($LASTEXITCODE -eq 0) { $script:PyExe = $cand; break }
}
if (-not $script:PyExe) {
    Fail '没有找到 Python，请安装 Python 3.10 以上版本，安装时勾选 Add Python to PATH。'
}

$verRes = Invoke-Py @('-c', 'import platform;print(platform.python_version())')
$pyVer = ([string]$verRes.Out).Trim()
Write-Host ('[1/3] Python ' + $pyVer + ' 已就绪')

# ---------- 2/3 检查依赖 ----------
$depRes = Invoke-Py @('-c', 'import fastapi,uvicorn')
if ($depRes.Code -ne 0) {
    Write-Host '      首次运行，正在安装 fastapi / uvicorn，请稍候 ...'
    & $script:PyExe -m pip install -r (Join-Path $Backend 'requirements.txt')
    if ($LASTEXITCODE -ne 0) {
        Fail '依赖安装失败，请检查网络后重新双击本文件。'
    }
}
Write-Host '      依赖 fastapi / uvicorn 已就绪'

function Test-Health([int]$Port) {
    $code = "import sys,json,urllib.request`ntry:`n    d=json.load(urllib.request.urlopen('http://127.0.0.1:$Port/api/health',timeout=1))`n    sys.exit(0 if d.get('service')=='petturst-api' else 1)`nexcept Exception:`n    sys.exit(1)"
    $res = Invoke-Py @('-c', $code)
    return ($res.Code -eq 0)
}

function Test-PortBusy([int]$Port) {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $iar = $client.BeginConnect('127.0.0.1', $Port, $null, $null)
        if ($iar.AsyncWaitHandle.WaitOne(600, $false)) {
            $client.EndConnect($iar)
            return $true
        }
        return $false
    } catch {
        return $false
    } finally {
        $client.Close()
    }
}

# ---------- 选端口：先复用已有后端，否则找空闲端口 ----------
$Port = 0
$reused = $false

if ($env:PETTRUST_PORT) {
    $Port = [int]$env:PETTRUST_PORT
    if (Test-Health $Port) {
        $reused = $true
        Write-Host ("[2/3] $Port 端口已有宠信后端在运行，直接复用")
    } else {
        Write-Host ("[2/3] 使用指定端口 $Port 启动后端")
    }
} else {
    foreach ($p in @(8000, 8001, 8002, 8003, 8004, 8005)) {
        if (Test-Health $p) { $Port = $p; $reused = $true; break }
        if (-not (Test-PortBusy $p)) { $Port = $p; $reused = $false; break }
    }
    if ($Port -eq 0) { $Port = 8000; $reused = $false }
    if ($reused) {
        Write-Host ("[2/3] $Port 端口已有宠信后端在运行，直接复用")
    } else {
        Write-Host ("[2/3] 启动后端：http://127.0.0.1:$Port")
    }
}

if (-not $reused) {
    $title = '宠信 PetTrust 官网后端 - 关闭本窗口即停止服务'
    $cmdLine = '/k title ' + $title + ' & cd /d "' + $Backend + '" & "' + $script:PyExe + '" -m uvicorn app:app --host 127.0.0.1 --port ' + $Port
    try {
        Start-Process -FilePath 'cmd.exe' -ArgumentList $cmdLine | Out-Null
    } catch {
        Fail ('无法启动后端进程：' + $_.Exception.Message)
    }

    # ---------- 3/3 等待服务启动 ----------
    Write-Host '[3/3] 等待服务启动并自动打开页面 ...'
    $ok = $false
    for ($i = 0; $i -lt 40; $i++) {
        Start-Sleep -Milliseconds 900
        if (Test-Health $Port) { $ok = $true; break }
    }
    if (-not $ok) {
        Fail '等待超过 30 秒仍没有启动成功，请查看新弹出的「宠信 PetTrust 官网后端」窗口里的报错。'
    }
}

Write-Host ''
Write-Host '----------------------------------------------------------'
Write-Host ("  前端页面: http://127.0.0.1:$Port/")
Write-Host ("  接口文档: http://127.0.0.1:$Port/docs")
Write-Host '  停止服务: 关闭「宠信 PetTrust 官网后端」那个窗口'
Write-Host '----------------------------------------------------------'
Write-Host ''

if ($env:PETTRUST_NO_BROWSER -ne '1') {
    Start-Process ("http://127.0.0.1:$Port/") | Out-Null
    Start-Sleep -Seconds 2
}
exit 0