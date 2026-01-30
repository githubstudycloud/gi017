#!/bin/bash

echo "===================================="
echo "运行GLM代理服务器测试示例"
echo "===================================="
echo ""

echo "[1/3] 运行OpenAI格式示例..."
echo ""
python3 examples/openai_example.py

echo ""
echo "===================================="
echo ""

echo "[2/3] 运行Claude Code格式示例..."
echo ""
python3 examples/claude_example.py

echo ""
echo "===================================="
echo ""

echo "[3/3] 运行增强工具接口示例..."
echo ""
python3 examples/enhanced_tools_example.py

echo ""
echo "===================================="
echo "所有示例运行完毕！"
echo "===================================="
