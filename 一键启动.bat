@echo off
setlocal EnableExtensions
chcp 936 >nul 2>nul
title 宠信 PetTrust 官网 · 一键启动
cd /d "%~dp0"

set "BACKEND=backend"
set "PYTHON=python"
set "PORT="
set "TRIES=0"

echo ==========================================================
echo    宠信 PetTrust  宠物托运官网   一键启动
echo    前端页面 + Python 后端（FastAPI + SQLite）
echo ==========================================================
echo.

if not exist "%BACKEND%\app.py" (
  echo [错误] 没找到 backend\app.py，请确认本文件与 backend 文件夹在同一层。
  echo.
  pause
  exit /b 1
)

rem ---------- 1/3 检查 Python ----------
%PYTHON% -c "import sys" >nul 2>nul
if errorlevel 1 (
  set "PYTHON=py"
  py -c "import sys" >nul 2>nul
  if errorlevel 1 (
    echo [错误] 没有找到 Python，请安装 Python 3.10 以上版本，
    echo        安装时勾选 Add Python to PATH。
    echo.
    pause
    exit /b 1
  )
)
for /f "delims=" %%v in ('%PYTHON% -c "import platform;print(platform.python_version())"') do set "PYVER=%%v"
echo [1/3] Python %PYVER% 已就绪

rem ---------- 2/3 检查依赖 ----------
%PYTHON% -c "import fastapi,uvicorn" >nul 2>nul
if errorlevel 1 (
  echo       首次运行，正在安装 fastapi / uvicorn，请稍候 ...
  %PYTHON% -m pip install -r "%BACKEND%\requirements.txt"
  if errorlevel 1 (
    echo [错误] 依赖安装失败，请检查网络后重新双击本文件。
    echo.
    pause
    exit /b 1
  )
)
echo       依赖 fastapi / uvicorn 正常

rem ---------- 已有后端在跑就直接复用 ----------
call :health 8000
if not errorlevel 1 (
  set "PORT=8000"
  echo [2/3] 8000 端口已有后端在运行，直接复用
  goto :open
)

rem ---------- 选一个空闲端口 ----------
for %%p in (8000 8001 8002 8003 8004 8005) do (
  if not defined PORT (
    call :busy %%p
    if errorlevel 1 set "PORT=%%p"
  )
)
if not defined PORT set "PORT=8000"

rem ---------- 启动后端 ----------
echo [2/3] 启动后端：http://127.0.0.1:%PORT%
start "宠信 PetTrust 官网后端 (关闭本窗口即停止服务)" cmd /k "cd /d %BACKEND% && %PYTHON% -m uvicorn app:app --host 127.0.0.1 --port %PORT%"

rem ---------- 3/3 等后端就绪后开浏览器 ----------
echo [3/3] 等待后端就绪，随后自动打开页面 ...
:wait
set /a TRIES+=1
call :health %PORT%
if not errorlevel 1 goto :open
if %TRIES% GEQ 40 (
  echo.
  echo [错误] 后端 40 秒内没有启动成功，请看"官网后端"窗口里的报错。
  echo.
  pause
  exit /b 1
)
ping -n 2 127.0.0.1 >nul
goto :wait

:open
echo.
echo ----------------------------------------------------------
echo   前端页面: http://127.0.0.1:%PORT%/
echo   接口文档: http://127.0.0.1:%PORT%/docs
echo   停止服务: 关闭"宠信 PetTrust 官网后端"那个窗口
echo ----------------------------------------------------------
echo.
start "" "http://127.0.0.1:%PORT%/"
ping -n 4 127.0.0.1 >nul
exit /b 0

rem ---------- 子过程 ----------
:health
%PYTHON% -c "import sys,json,urllib.request;d=json.load(urllib.request.urlopen('http://127.0.0.1:%1/api/health',timeout=1));sys.exit(0 if d.get('service')=='petturst-api' else 1)" >nul 2>nul
exit /b %errorlevel%

:busy
%PYTHON% -c "import socket,sys;s=socket.socket();s.settimeout(0.6);sys.exit(0 if s.connect_ex(('127.0.0.1',%1))==0 else 1)" >nul 2>nul
exit /b %errorlevel%