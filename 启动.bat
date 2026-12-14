@echo off
setlocal EnableDelayedExpansion
chcp 936 >nul 2>nul
title 宠信 PetTrust 一键启动
cd /d "%~dp0"

rem ============================================================
rem  宠信 PetTrust 一键启动脚本
rem    双击运行           正常启动（自动装依赖 / 灌数据 / 开浏览器）
rem    启动.bat check     只做环境自检，不启动服务
rem    启动.bat dev       开发模式（Vite 热更新，访问 8080）
rem    启动.bat rebuild   强制重新构建前端后再启动
rem    启动.bat reset     清空订单类数据并重新生成样本
rem    启动.bat stop      停止 3000 / 8080 上的服务
rem ============================================================

set "ROOT=%~dp0"
set "SERVER=%ROOT%server"
set "CLIENT=%ROOT%client"
set "VENVPY=%SERVER%\.venv\Scripts\python.exe"
set "URL=http://127.0.0.1:3000"
set "MODE=%~1"
if "%MODE%"=="" set "MODE=start"

echo.
echo  ============================================================
echo    宠信 PetTrust   宠物上门托管平台
echo    Vue 2 + FastAPI + MySQL   一键启动
echo  ============================================================
echo.

if /i "%MODE%"=="help" goto :sec_help
if /i "%MODE%"=="-h" goto :sec_help
if /i "%MODE%"=="stop" goto :sec_stop
if /i "%MODE%"=="dev" goto :flow_dev
goto :flow_main

rem ======================== 主流程 ========================

:flow_main
echo [1/6] 检查运行环境...
if exist "%VENVPY%" goto :step1_ok
call :pick_python
if not defined PYCMD goto :err_python
echo       首次运行，创建 Python 虚拟环境（约 10 秒）...
%PYCMD% -m venv "%SERVER%\.venv"
if errorlevel 1 goto :err_venv
:step1_ok
if not exist "%VENVPY%" goto :err_venv
echo       Python 环境就绪。

echo [2/6] 检查 Python 依赖...
if exist "%SERVER%\.venv\Lib\site-packages\fastapi" goto :step2_ok
echo       首次运行，安装依赖（约 40 秒）...
"%VENVPY%" -m pip install --disable-pip-version-check -q -r "%SERVER%\requirements.txt"
if not errorlevel 1 goto :step2_ok
echo       直连 PyPI 超时，改用阿里云镜像重试...
"%VENVPY%" -m pip install --disable-pip-version-check -q -i https://mirrors.aliyun.com/pypi/simple -r "%SERVER%\requirements.txt"
if errorlevel 1 goto :err_pip
:step2_ok
echo       依赖就绪。

echo [3/6] 检查配置与数据库...
if exist "%SERVER%\.env" goto :step3_ok
echo       未找到 server\.env，已从模板生成，请填写 MySQL 口令...
copy /y "%SERVER%\.env.example" "%SERVER%\.env" >nul
notepad "%SERVER%\.env"
echo       保存并关闭记事本后，按任意键继续...
pause >nul
:step3_ok
call :check_mysql
if errorlevel 1 goto :err_mysql
echo       MySQL 3306 可连接。

echo [4/6] 准备演示数据...
pushd "%SERVER%"
if /i "%MODE%"=="reset" "%VENVPY%" -m app.seed --reset > "%TEMP%\pt_seed.log" 2>&1
if /i not "%MODE%"=="reset" "%VENVPY%" -m app.seed > "%TEMP%\pt_seed.log" 2>&1
set "SEEDRC=%ERRORLEVEL%"
popd
if not "%SEEDRC%"=="0" goto :err_seed
echo       数据就绪（12 位宠托师 / 26 只宠物 / 60 笔订单）。

if /i "%MODE%"=="check" goto :sec_check_done

echo [5/6] 检查前端产物...
if /i "%MODE%"=="rebuild" rmdir /s /q "%CLIENT%\dist" 2>nul
if exist "%CLIENT%\dist\index.html" goto :step5_ok
where npm >nul 2>nul
if errorlevel 1 goto :err_npm
echo       未找到构建产物，开始构建（首次约 30 秒）...
pushd "%CLIENT%"
if not exist node_modules call npm install --no-audit --no-fund
call npm run build
set "BUILDRC=%ERRORLEVEL%"
popd
if not "%BUILDRC%"=="0" goto :err_build
:step5_ok
echo       前端产物就绪。

echo [6/6] 启动服务...
call :free_port 3000
if errorlevel 1 goto :err_port
echo.
echo   访问地址   %URL%
echo   接口文档   %URL%/docs
echo   演示账号   宠主   13811112222 / owner123
echo              宠托师 13833334444 / sitter123
echo.
echo   关闭本窗口即停止服务。
echo.
start "" /min cmd /c "ping -n 5 127.0.0.1 >nul & start %URL%"
pushd "%SERVER%"
"%VENVPY%" -m uvicorn app.main:app --host 127.0.0.1 --port 3000
popd
echo.
echo 服务已停止。按任意键关闭窗口。
pause >nul
exit /b 0

rem ======================== 开发模式 ========================

:flow_dev
echo [dev] 后端 + 前端热更新
if not exist "%VENVPY%" goto :err_venv_dev
call :check_mysql
if errorlevel 1 goto :err_mysql
pushd "%SERVER%"
"%VENVPY%" -m app.seed > "%TEMP%\pt_seed.log" 2>&1
popd
call :free_port 3000
if errorlevel 1 goto :err_port
start "PetTrust 后端" cmd /k ""%VENVPY%" -m uvicorn app.main:app --reload --port 3000"
where npm >nul 2>nul
if errorlevel 1 goto :err_npm
pushd "%CLIENT%"
if not exist node_modules call npm install --no-audit --no-fund
start "" /min cmd /c "ping -n 7 127.0.0.1 >nul & start http://localhost:8080"
echo.
echo   前端（热更新） http://localhost:8080
echo   后端接口      %URL%/docs
echo   关闭本窗口只停前端，后端在另一个窗口。
echo.
call npm run dev
popd
pause
exit /b 0

rem ======================== 子过程 ========================

:pick_python
set "PYCMD="
py -3.13 -c "import sys" >nul 2>nul
if not errorlevel 1 set "PYCMD=py -3.13"
if defined PYCMD exit /b 0
py -3.12 -c "import sys" >nul 2>nul
if not errorlevel 1 set "PYCMD=py -3.12"
if defined PYCMD exit /b 0
py -3.11 -c "import sys" >nul 2>nul
if not errorlevel 1 set "PYCMD=py -3.11"
if defined PYCMD exit /b 0
python -c "import sys" >nul 2>nul
if not errorlevel 1 set "PYCMD=python"
exit /b 0

:check_mysql
powershell -NoProfile -Command "$c=New-Object Net.Sockets.TcpClient; try{$c.Connect('127.0.0.1',3306); exit 0}catch{exit 1}finally{$c.Close()}" >nul 2>nul
if errorlevel 1 exit /b 1
exit /b 0

:free_port
rem 端口空闲则直接返回；若被上次残留的 python 占用则回收
powershell -NoProfile -Command "$c=Get-NetTCPConnection -LocalPort %~1 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1; if($c){$p=Get-Process -Id $c.OwningProcess -ErrorAction SilentlyContinue; if($p){Write-Output ($p.ProcessName + ' ' + $p.Id)}else{Write-Output 'none 0'}}else{Write-Output 'none 0'}" > "%TEMP%\pt_port.txt" 2>nul
set "PNAME=none"
set "PPID=0"
set /p PINFO=<"%TEMP%\pt_port.txt"
for /f "tokens=1,2" %%a in ("%PINFO%") do set "PNAME=%%a" & set "PPID=%%b"
if /i "%PNAME%"=="none" exit /b 0
if /i "%PNAME%"=="python" goto :free_port_kill
echo       [提示] 端口 %~1 被 %PNAME%（PID %PPID%）占用，请先关闭它。
exit /b 1
:free_port_kill
taskkill /f /pid %PPID% >nul 2>nul
echo       已回收上次运行残留的服务进程（PID %PPID%）。
ping -n 2 127.0.0.1 >nul
exit /b 0

rem ======================== 模式 ========================

:sec_check_done
echo.
echo  自检通过：环境、依赖、MySQL、演示数据、前端产物均就绪。
echo  直接双击「启动.bat」即可运行。
echo.
pause
exit /b 0

:sec_stop
echo [停止] 关闭占用 3000 / 8080 的进程...
powershell -NoProfile -Command "foreach($port in 3000,8080){Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | ForEach-Object {$p=Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue; if($p){Write-Host ('  停止 ' + $p.ProcessName + ' PID=' + $p.Id + ' 端口=' + $port); Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue}}}"
echo 完成。
pause
exit /b 0

:sec_help
echo  用法：启动.bat [参数]
echo.
echo    无参数    正常启动（自动装依赖 / 灌数据 / 开浏览器）
echo    check     只做环境自检，不启动服务
echo    dev       开发模式（Vite 热更新，访问 8080）
echo    rebuild   强制重新构建前端后再启动
echo    reset     清空订单类数据并重新生成样本
echo    stop      停止 3000 / 8080 上的服务
echo.
pause
exit /b 0

rem ======================== 错误 ========================

:err_port
echo.
echo  [错误] 3000 端口被其他程序占用，已中止。
echo         请关闭占用程序，或执行：启动.bat stop
pause
exit /b 1

:err_python
echo.
echo  [错误] 未找到 Python 3.11 / 3.12 / 3.13。
echo         请先安装：https://www.python.org/downloads/
pause
exit /b 1

:err_venv
echo.
echo  [错误] 虚拟环境创建或启用失败。
echo         可手动执行：py -3.13 -m venv server\.venv
pause
exit /b 1

:err_venv_dev
echo.
echo  [错误] 开发模式需要先跑一次正常启动（生成 Python 环境）。
pause
exit /b 1

:err_pip
echo.
echo  [错误] Python 依赖安装失败，请检查网络。
echo         手动安装：server\.venv\Scripts\python.exe -m pip install -r server\requirements.txt
pause
exit /b 1

:err_mysql
echo.
echo  [错误] 连不上 MySQL 127.0.0.1:3306。
echo         1) 启动服务：net start MySQL80
echo         2) 检查 server\.env 的 MYSQL_HOST / MYSQL_PORT
pause
exit /b 1

:err_seed
echo.
echo  [错误] 演示数据初始化失败（日志：%TEMP%\pt_seed.log）。
echo         常见原因：server\.env 里的 MYSQL_PASSWORD 不正确。
echo         日志末尾：
powershell -NoProfile -Command "Get-Content '%TEMP%\pt_seed.log' -Tail 8 -ErrorAction SilentlyContinue"
pause
exit /b 1

:err_npm
echo.
echo  [错误] 未找到 Node.js / npm，且前端还没构建。
echo         请安装 Node.js 16+，或手动执行：cd client ^&^& npm install ^&^& npm run build
pause
exit /b 1

:err_build
echo.
echo  [错误] 前端构建失败，请查看上方 npm 输出。
pause
exit /b 1