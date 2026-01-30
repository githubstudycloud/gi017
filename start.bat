@echo off
chcp 65001 >nul
echo ====================================
echo GLM代理服务器启动脚本
echo ====================================
echo.

echo 正在检查依赖...
python -m pip install -r requirements.txt

echo.
echo 启动代理服务器...
echo.
python app.py

pause
