#!/bin/bash

echo "===================================="
echo "GLM代理服务器启动脚本"
echo "===================================="
echo ""

echo "正在检查依赖..."
pip3 install -r requirements.txt

echo ""
echo "启动代理服务器..."
echo ""
python3 app.py
