@echo off
cd /d "%~dp0"
title Obsidian插件汉化工具

echo.
echo ==========================================
echo       Obsidian插件汉化工具 - 本地环境
echo ==========================================
echo.

echo 检查虚拟环境...
if not exist "venv" (
    echo 创建虚拟环境...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo 创建虚拟环境失败
        pause
        exit /b 1
    )
)

echo 检查Python环境...
if exist "venv\Scripts\python.exe" (
    set PYTHON_CMD=venv\Scripts\python.exe
    echo 找到本地Python环境
) else (
    echo 未找到本地Python环境
    pause
    exit /b 1
)

echo.
echo Python路径: %PYTHON_CMD%
echo.

echo 安装依赖包...
%PYTHON_CMD% -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo 依赖安装失败
    pause
    exit /b 1
)

echo 依赖安装完成
echo.

echo ==========================================
echo 启动服务
echo ==========================================
echo.
echo 服务地址: http://localhost:5000
echo 浏览器将自动打开
echo 按Ctrl+C可以停止服务
echo.

echo 3秒后启动服务...
timeout /t 3 /nobreak >nul

echo 启动翻译服务器...
start http://localhost:5000

:: 完全隐藏窗口启动服务器
start /B "" %PYTHON_CMD% server.py

:: 延迟1秒后自动关闭当前窗口
timeout /t 1 /nobreak >nul
exit
