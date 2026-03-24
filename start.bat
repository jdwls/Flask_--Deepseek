@echo off
echo 正在启动Flask AI问答系统...
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误：未找到Python，请先安装Python 3.7+
    pause
    exit /b 1
)

REM 检查依赖是否安装
echo 检查依赖包...
pip show Flask >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖包...
    pip install -r requirements.txt
)

REM 启动应用
echo.
echo 启动Flask应用...
echo 访问地址：http://localhost:7878
echo 学生端：http://localhost:7878/
echo 教师端：http://localhost:7878/admin
echo.
echo 按Ctrl+C停止服务
echo.

python app.py

pause