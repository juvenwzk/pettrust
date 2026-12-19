# 宠信 PetTrust 一键启动脚本（由根目录 一键启动.bat 调用）
# 技术栈：Spring Boot 2.7（JDK 8，内嵌 Tomcat + 打包后的 Vue 3 静态页面）+ MySQL 8
# 兼容 Windows PowerShell 5.1 与 PowerShell 7
# 可选环境变量：
#   PETTRUST_PORT        强制使用指定端口（默认在 8080~8085 中自动挑选空闲端口）
#   PETTRUST_NO_BROWSER  设置为 1 时不自动打开浏览器（调试用）
#   DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME  传给 Spring Boot（默认 127.0.0.1:3306 / root / 123456 / pettrust_db）

$ErrorActionPreference = 'Continue'
$Root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $Root
try { $Host.UI.RawUI.WindowTitle = '宠信 PetTrust · 一键启动' } catch { }

$Backend = Join-Path $Root 'backend-springboot'
$Frontend = Join-Path $Root 'frontend'
$Jar = Join-Path $Backend 'target\pettrust-server.jar'
$StaticIndex = Join-Path $Backend 'src\main\resources\static\index.html'

function Fail([string]$Message) {
    Write-Host ''
    Write-Host ('[错误] ' + $Message) -ForegroundColor Red
    Write-Host ''
    exit 1
}

Write-Host '=========================================================='
Write-Host '   宠信 PetTrust  宠物托运官网   一键启动'
Write-Host '   后端：Spring Boot 2.7 + JDK 8 + MySQL 8   前端：Vue 3 + Vite'
Write-Host '=========================================================='
Write-Host ''

if (-not (Test-Path -LiteralPath $Backend)) {
    Fail '没找到 backend-springboot 文件夹，请确认本文件与 backend-springboot 在同一层。'
}

# ---------- 1/4 检查 MySQL ----------
$DbHost = if ($env:DB_HOST) { $env:DB_HOST } else { '127.0.0.1' }
$DbPort = if ($env:DB_PORT) { [int]$env:DB_PORT } else { 3306 }
$DbName = if ($env:DB_NAME) { $env:DB_NAME } else { 'pettrust_db' }

function Test-Tcp([string]$TargetHost, [int]$TargetPort, [int]$TimeoutMs = 800) {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $iar = $client.BeginConnect($TargetHost, $TargetPort, $null, $null)
        if ($iar.AsyncWaitHandle.WaitOne($TimeoutMs, $false)) {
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

if (-not (Test-Tcp $DbHost $DbPort)) {
    Write-Host ("[1/4] MySQL 端口 $DbHost`:$DbPort 未监听，尝试启动本机 MySQL 服务 ...")
    $svc = Get-Service -Name 'MySQL*' -ErrorAction SilentlyContinue | Where-Object { $_.Status -eq 'Stopped' } | Select-Object -First 1
    if ($svc) {
        try { Start-Service -Name $svc.Name -ErrorAction Stop } catch { }
        for ($i = 0; $i -lt 20; $i++) {
            Start-Sleep -Milliseconds 800
            if (Test-Tcp $DbHost $DbPort) { break }
        }
    }
    if (-not (Test-Tcp $DbHost $DbPort)) {
        Fail ("连不上 MySQL（$DbHost`:$DbPort）。请确认 MySQL 8 服务已启动（服务名通常为 MySQL80），" +
              "并确认账号密码：默认 root / 123456，可在系统环境变量里设置 DB_USER、DB_PASSWORD、DB_NAME、DB_HOST、DB_PORT 覆盖。")
    }
}
Write-Host ("[1/4] MySQL 已就绪：$DbHost`:$DbPort（数据库 $DbName，首次启动自动建库建表并写入演示数据）")

# ---------- 2/4 检查 JDK 8（优先 JDK 8，未安装时兼容更高版本运行） ----------
function Get-JavaMajor([string]$Exe) {
    try {
        $out = (& $Exe -version 2>&1 | Out-String)
        if ($out -match 'version "(\d+)(?:\.(\d+))?') {
            if ($Matches[1] -eq '1' -and $Matches[2]) { return [int]$Matches[2] }
            return [int]$Matches[1]
        }
    } catch { }
    return 0
}

$javaCandidates = New-Object System.Collections.Generic.List[string]
if ($env:JAVA_HOME) { $javaCandidates.Add((Join-Path $env:JAVA_HOME 'bin\java.exe')) }
$javaCmd = Get-Command java -ErrorAction SilentlyContinue
if ($javaCmd) { $javaCandidates.Add($javaCmd.Source) }
foreach ($base in @('C:\Program Files\Java', 'C:\Program Files\Eclipse Adoptium', 'C:\Program Files\Microsoft', 'C:\Program Files\Zulu', 'C:\Program Files\Amazon Corretto')) {
    if (Test-Path -LiteralPath $base) {
        Get-ChildItem -LiteralPath $base -Filter 'java.exe' -Recurse -ErrorAction SilentlyContinue |
            ForEach-Object { $javaCandidates.Add($_.FullName) }
    }
}

$JavaExe = $null
$JavaVer = 0
$FallbackExe = $null
$FallbackVer = 0
foreach ($cand in $javaCandidates) {
    if ($cand -and (Test-Path -LiteralPath $cand)) {
        $maj = Get-JavaMajor $cand
        if ($maj -eq 8) { $JavaExe = $cand; $JavaVer = $maj; break }
        if ($maj -gt 8 -and -not $FallbackExe) { $FallbackExe = $cand; $FallbackVer = $maj }
    }
}
if (-not $JavaExe -and $FallbackExe) {
    $JavaExe = $FallbackExe
    $JavaVer = $FallbackVer
    Write-Host ("[2/4] 未找到 JDK 8，改用 Java " + $JavaVer + " 运行（后端为 Java 8 字节码，可在更高版本上兼容运行）")
}
if (-not $JavaExe) {
    Fail '没有找到 JDK 8 或更高版本。请安装 JDK 8（如 https://adoptium.net/ 或 Oracle JDK 8），安装后重新双击本文件。'
}
$JavaHome = Split-Path -Parent (Split-Path -Parent $JavaExe)
Write-Host ("[2/4] Java " + $JavaVer + " 已就绪：" + $JavaExe)

# ---------- 3/4 确保后端 jar 存在 ----------
if (-not (Test-Path -LiteralPath $Jar)) {
    if (-not (Test-Path -LiteralPath $StaticIndex)) {
        $npmCmd = Get-Command npm -ErrorAction SilentlyContinue
        if ($npmCmd -and (Test-Path -LiteralPath (Join-Path $Frontend 'package.json'))) {
            Write-Host '[3/4] 未找到前端构建产物，先执行 npm install 与 npm run build ...'
            Push-Location -LiteralPath $Frontend
            if (-not (Test-Path -LiteralPath 'node_modules')) { & npm install --no-audit --no-fund }
            & npm run build
            $buildCode = $LASTEXITCODE
            Pop-Location
            if ($buildCode -ne 0) { Fail '前端构建失败，请在 frontend 目录执行 npm install 与 npm run build 查看报错。' }
        } else {
            Fail '未找到后端 jar，也没有找到前端构建产物 static/index.html。请安装 Node.js 20+ 与 Maven 3.9+ 后重试，或直接使用已打包好的 backend-springboot\target\pettrust-server.jar。'
        }
    }

    $mvnExe = $null
    if (Test-Path -LiteralPath (Join-Path $Backend 'mvnw.cmd')) {
        $mvnExe = Join-Path $Backend 'mvnw.cmd'
    } else {
        $mvnCmd = Get-Command mvn -ErrorAction SilentlyContinue
        if ($mvnCmd) { $mvnExe = $mvnCmd.Source }
    }
    if (-not $mvnExe) { Fail '未找到 backend-springboot\target\pettrust-server.jar，也未找到 Maven（mvn / mvnw.cmd）。请安装 Maven 或使用已打包好的 jar。' }

    Write-Host '[3/4] 首次运行，正在用 Maven 打包 Spring Boot 可执行 jar（跳过测试）...'
    $env:JAVA_HOME = $JavaHome
    $env:MAVEN_OPTS = '-Dfile.encoding=UTF-8'
    Push-Location -LiteralPath $Backend
    & $mvnExe -B -q -DskipTests package
    $pkgCode = $LASTEXITCODE
    Pop-Location
    if ($pkgCode -ne 0 -or -not (Test-Path -LiteralPath $Jar)) {
        Fail 'Maven 打包失败。请在有网络的机器上执行 backend-springboot\mvnw.cmd -DskipTests package 查看详细报错。'
    }
}
$jarInfo = Get-Item -LiteralPath $Jar
Write-Host ('[3/4] 后端程序已就绪：' + $jarInfo.Name + '（' + [math]::Round($jarInfo.Length / 1MB, 1) + ' MB）')

# ---------- 选端口：先复用已有后端，否则找空闲端口 ----------
function Test-Health([int]$Port) {
    try {
        $resp = Invoke-WebRequest -Uri ("http://127.0.0.1:$Port/api/health") -UseBasicParsing -TimeoutSec 2
        if ([int]$resp.StatusCode -ne 200) { return $false }
        $json = $resp.Content | ConvertFrom-Json
        return ($json.service -eq 'pettrust-api')
    } catch {
        return $false
    }
}

$Port = 0
$reused = $false

if ($env:PETTRUST_PORT) {
    $Port = [int]$env:PETTRUST_PORT
    if (Test-Health $Port) {
        $reused = $true
        Write-Host ("[4/4] $Port 端口已有宠信后端在运行，直接复用")
    } else {
        Write-Host ("[4/4] 使用指定端口 $Port 启动后端")
    }
} else {
    foreach ($p in @(8080, 8081, 8082, 8083, 8084, 8085)) {
        if (Test-Health $p) { $Port = $p; $reused = $true; break }
        if (-not (Test-Tcp '127.0.0.1' $p 400)) { $Port = $p; $reused = $false; break }
    }
    if ($Port -eq 0) { $Port = 8080; $reused = $false }
    if ($reused) {
        Write-Host ("[4/4] $Port 端口已有宠信后端在运行，直接复用")
    } else {
        Write-Host ("[4/4] 启动 Spring Boot 后端：http://127.0.0.1:$Port")
    }
}

if (-not $reused) {
    $title = '宠信 PetTrust 后端 - 关闭本窗口即停止服务'
    $cmdLine = '/k title ' + $title + ' & "' + $JavaExe + '" -Dfile.encoding=UTF-8 -jar "' + $Jar + '" --server.port=' + $Port
    try {
        Start-Process -FilePath 'cmd.exe' -ArgumentList $cmdLine -WorkingDirectory $Root | Out-Null
    } catch {
        Fail ('无法启动后端进程：' + $_.Exception.Message)
    }

    Write-Host '      正在等待 Spring Boot 启动（首次初始化数据库约需 5~15 秒）...'
    $ok = $false
    for ($i = 0; $i -lt 60; $i++) {
        Start-Sleep -Milliseconds 1000
        if (Test-Health $Port) { $ok = $true; break }
    }
    if (-not $ok) {
        Fail ('等待超过 60 秒仍没有启动成功。请查看新弹出的「宠信 PetTrust 后端」窗口：' +
              '常见原因是 MySQL 密码与默认 123456 不一致（设置环境变量 DB_PASSWORD 后重试）或端口被占用。')
    }
}

Write-Host ''
Write-Host '----------------------------------------------------------'
Write-Host ("  页面地址: http://127.0.0.1:$Port/")
Write-Host ("  调度后台: http://127.0.0.1:$Port/#/admin")
Write-Host ("  健康检查: http://127.0.0.1:$Port/api/health")
Write-Host '  演示账号: 普通用户 kangcode / pt123456   调度管理员 admin / pt123456'
Write-Host ("  数据存储: MySQL $DbHost`:$DbPort / $DbName")
Write-Host '  停止服务: 关闭「宠信 PetTrust 后端」那个窗口'
Write-Host '----------------------------------------------------------'
Write-Host ''

if ($env:PETTRUST_NO_BROWSER -ne '1') {
    Start-Process ("http://127.0.0.1:$Port/") | Out-Null
    Start-Sleep -Seconds 2
}
exit 0