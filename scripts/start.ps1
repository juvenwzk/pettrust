# 宠信 PetTrust · 一键启动（SpringBoot + MySQL）
# 由根目录 一键启动.bat 调用；也可以直接右键「使用 PowerShell 运行」。

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$app = Join-Path $root 'backend-springboot'
$jar = Join-Path $app 'target\pettrust-server.jar'

Write-Host '=========================================================='
Write-Host '   宠信 PetTrust 宠物上门托管   一键启动'
Write-Host '   后端：SpringBoot 3 + MySQL 8    前端：Vue 2.7 + jQuery'
Write-Host '=========================================================='
Write-Host ''

if (-not (Test-Path (Join-Path $app 'pom.xml'))) {
    Write-Host "[错误] 没找到 backend-springboot\pom.xml，请确认脚本和项目目录在一起。" -ForegroundColor Red
    exit 1
}

# ---------------------------------------------------------------- 1/4 找 JDK 17+
function Get-JavaVersionText([string]$exe) {
    # java -version 的输出走 stderr，在 PowerShell 5.1 里会被当成错误流，这里临时放宽
    $prev = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $out = (& $exe -version 2>&1 | Out-String)
    } catch {
        $out = ''
    } finally {
        $ErrorActionPreference = $prev
    }
    return $out
}

function Get-JavaMajor([string]$exe) {
    $out = Get-JavaVersionText $exe
    if ($out -match 'version "(\d+)(\.(\d+))?') {
        $first = [int]$Matches[1]
        if ($first -eq 1 -and $Matches[3]) { return [int]$Matches[3] }
        return $first
    }
    return 0
}

$candidates = New-Object System.Collections.ArrayList
if ($env:JAVA_HOME) { [void]$candidates.Add((Join-Path $env:JAVA_HOME 'bin\java.exe')) }
foreach ($base in @('C:\Program Files\Java', 'C:\Program Files\Eclipse Adoptium', 'C:\Program Files\Microsoft')) {
    if (Test-Path $base) {
        Get-ChildItem $base -Directory -ErrorAction SilentlyContinue |
            Sort-Object Name -Descending |
            ForEach-Object { [void]$candidates.Add((Join-Path $_.FullName 'bin\java.exe')) }
    }
}
[void]$candidates.Add('java')

$javaExe = $null
$javaHome = $null
$javaVersion = ''
foreach ($c in $candidates) {
    if ($c -ne 'java' -and -not (Test-Path $c)) { continue }
    $major = Get-JavaMajor $c
    if ($major -ge 17) {
        $javaExe = $c
        $raw = Get-JavaVersionText $c
        if ($raw -match 'version "([^"]+)"') { $javaVersion = $Matches[1] } else { $javaVersion = $raw.Trim() }
        if ($c -ne 'java') { $javaHome = Split-Path -Parent (Split-Path -Parent $c) }
        break
    }
}
if (-not $javaExe) {
    Write-Host '[错误] 没找到 JDK 17 或以上版本。' -ForegroundColor Red
    Write-Host '       装一个 JDK 17/21（Oracle 或 Temurin），或在环境变量里设 JAVA_HOME 指向它。'
    exit 1
}
Write-Host "[1/4] Java 已就绪：$javaVersion"
if ($javaHome) { $env:JAVA_HOME = $javaHome }

# ---------------------------------------------------------------- 2/4 读数据库配置
$envFile = Join-Path $app 'mysql.env'
if (-not (Test-Path $envFile)) {
    $example = Join-Path $app 'mysql.env.example'
    if (Test-Path $example) {
        Copy-Item -LiteralPath $example -Destination $envFile -ErrorAction SilentlyContinue
        Write-Host '[2/4] 没找到 mysql.env，已按模板生成一份（root / 空密码 / 3306）'
        Write-Host '      有密码就打开 backend-springboot\mysql.env 填 DB_PASSWORD 再重跑。'
    } else {
        Write-Host '[2/4] 没找到 mysql.env，按 root / 空密码 连 127.0.0.1:3306'
    }
}
if (Test-Path $envFile) {
    Get-Content $envFile | ForEach-Object {
        $line = $_.Trim()
        if ($line -and -not $line.StartsWith('#')) {
            $kv = $line.Split('=', 2)
            if ($kv.Count -eq 2) {
                $key = $kv[0].Trim()
                $val = $kv[1].Trim()
                if ($key -in @('DB_HOST', 'DB_PORT', 'DB_USER', 'DB_PASSWORD', 'DB_NAME')) {
                    Set-Item -Path ("Env:" + $key) -Value $val
                }
            }
        }
    }
    if ($env:DB_HOST) { Write-Host "[2/4] 数据库配置：$($env:DB_USER)@$($env:DB_HOST):$($env:DB_PORT)/$($env:DB_NAME)" }
}
if (-not $env:DB_HOST) { $env:DB_HOST = '127.0.0.1' }
if (-not $env:DB_PORT) { $env:DB_PORT = '3306' }
if (-not $env:DB_USER) { $env:DB_USER = 'root' }
if (-not $env:DB_NAME) { $env:DB_NAME = 'pettrust' }
# 前端 index.html / static/ 都在项目根，告诉后端去哪读
$env:APP_ROOT = $root

# ---------------------------------------------------------------- 3/4 打包
if (-not (Test-Path $jar)) {
    $mvn = (Get-Command mvn -ErrorAction SilentlyContinue)
    if (-not $mvn) {
        $found = Get-ChildItem 'C:\tools' -Directory -Filter 'apache-maven-*' -ErrorAction SilentlyContinue |
            Sort-Object Name -Descending | Select-Object -First 1
        if ($found) { $mvn = Join-Path $found.FullName 'bin\mvn.cmd' }
    }
    if (-not $mvn) {
        Write-Host '[错误] 还没打包，也没找到 mvn（Maven）。' -ForegroundColor Red
        Write-Host '       办法一：装 Maven 后重跑本脚本，会自动打包；'
        Write-Host '       办法二：把打好的 pettrust-server.jar 放进 backend-springboot\target\。'
        exit 1
    }
    $mvnPath = if ($mvn -is [string]) { $mvn } else { $mvn.Source }
    Write-Host '      未找到 jar，正在执行 mvn -DskipTests package（首次要下依赖，耐心等）...'
    & $mvnPath -q -DskipTests -f (Join-Path $app 'pom.xml') package
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $jar)) {
        Write-Host '[错误] 打包失败，请看上面的 Maven 输出。' -ForegroundColor Red
        exit 1
    }
}
Write-Host "[3/4] jar 就绪：backend-springboot\target\pettrust-server.jar"

# ---------------------------------------------------------------- 选端口
function Test-PetTrustHealth([int]$port) {
    try {
        $r = Invoke-RestMethod -Uri "http://127.0.0.1:$port/api/health" -TimeoutSec 2
        return ($r.engine -eq 'spring-boot')
    } catch { return $false }
}

function Test-PortInUse([int]$port) {
    try {
        $c = New-Object Net.Sockets.TcpClient
        $c.Connect('127.0.0.1', $port)
        $c.Close()
        return $true
    } catch { return $false }
}

$port = 0
if (Test-PetTrustHealth 8000) {
    $port = 8000
    Write-Host '      8000 端口已有本后端在跑，直接复用'
} else {
    foreach ($p in 8000, 8001, 8002, 8003, 8004, 8005) {
        if (-not (Test-PortInUse $p)) { $port = $p; break }
    }
}
if ($port -eq 0) {
    Write-Host '[错误] 8000~8005 都被占用了，先关掉占用的程序。' -ForegroundColor Red
    exit 1
}

if (-not (Test-PetTrustHealth $port)) {
    Write-Host "      启动后端：http://127.0.0.1:$port"
    # 单独开一个控制台窗口跑 java，日志同时写 backend-springboot\server.log；
    # 关掉那个窗口就等于停服务，和旧版一键启动的手感一致。
    $logFile = Join-Path $app 'server.log'
    if (Test-Path $logFile) { Remove-Item $logFile -ErrorAction SilentlyContinue }
    $cmdLine = 'title 宠信 PetTrust 后端 && "' + $javaExe + '" -jar "' + $jar + '" --server.port=' + $port + ' --app.root-dir="' + $root + '" > "' + $logFile + '" 2>&1'
    Start-Process -FilePath 'cmd.exe' -ArgumentList @('/c', $cmdLine) | Out-Null
}

# ---------------------------------------------------------------- 4/4 等后端起来
Write-Host '[4/4] 等待后端启动（第一次启动会自动建库建表、写演示数据）...'
$ok = $false
for ($i = 0; $i -lt 60; $i++) {
    if (Test-PetTrustHealth $port) { $ok = $true; break }
    Start-Sleep -Seconds 1
}
if (-not $ok) {
    Write-Host ''
    Write-Host '[错误] 60 秒内没起来，常见原因：' -ForegroundColor Red
    Write-Host '       1) MySQL 服务没启动（services.msc 里看 MySQL80）'
    Write-Host "       2) backend-springboot\mysql.env 里的账号密码不对（当前 $($env:DB_USER)@$($env:DB_HOST):$($env:DB_PORT)）"
    Write-Host '       3) 3306 端口被别的程序占用'
    $logFile = Join-Path $app 'server.log'
    if (Test-Path $logFile) {
        Write-Host ''
        Write-Host '      最近几行后端日志：'
        Get-Content $logFile -Tail 12 | ForEach-Object { Write-Host ("      " + $_) -ForegroundColor DarkGray }
    }
    exit 1
}

Write-Host ''
Write-Host '----------------------------------------------------------'
Write-Host "  前端页面 : http://127.0.0.1:$port/"
Write-Host "  健康检查 : http://127.0.0.1:$port/api/health"
Write-Host '  演示账号 : kangcode / pt123456'
Write-Host '  停止服务 : 关掉标题为「宠信 PetTrust 后端」的窗口'
Write-Host '----------------------------------------------------------'
Write-Host ''
Start-Process "http://127.0.0.1:$port/"
exit 0
