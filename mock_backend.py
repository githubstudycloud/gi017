"""模拟GLM后端服务器 - 用于测试"""
import json
import time
from flask import Flask, request, jsonify

app = Flask(__name__)


def create_mock_response(model, messages, max_tokens=4096):
    """创建模拟响应"""
    # 获取最后一条用户消息
    user_message = "你好"
    for msg in reversed(messages):
        if msg.get("role") == "user":
            user_message = msg.get("content", "")
            break

    # 生成模拟回复
    responses = {
        "Python": "Python是一种高级编程语言，具有简洁易读的语法、强大的标准库、跨平台支持等特点。",
        "递归": "递归函数是指在函数体内调用自身的函数。它通过将问题分解为更小的子问题来解决，通常需要一个终止条件。",
        "快速排序": "快速排序的时间复杂度平均为O(n log n)，空间复杂度为O(log n)（递归栈空间）。它是一种分治算法，选择一个基准元素，将数组分为小于、等于和大于基准的三部分。",
        "Hello World": '```python\nprint("Hello, World!")\n```',
        "天气": "今天天气晴朗，温度适宜。",
        "机器学习": "例如：垃圾邮件过滤器就是一个经典的机器学习应用，它通过学习已标记的邮件数据来自动识别垃圾邮件。",
        "API": "API（Application Programming Interface）是应用程序编程接口，它定义了软件组件之间交互的规范和方法。",
        "RESTful": "RESTful API是一种基于REST架构风格的API设计，使用HTTP方法（GET、POST、PUT、DELETE）来操作资源。",
        "斐波那契": '```python\ndef fibonacci(n):\n    if n <= 1:\n        return n\n    return fibonacci(n-1) + fibonacci(n-2)\n```',
    }

    response_text = responses.get("Python", f"我收到了你的消息：{user_message[:50]}...")
    for key, value in responses.items():
        if key in user_message:
            response_text = value
            break

    return {
        "id": f"chatcmpl-{int(time.time())}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": response_text
                },
                "finish_reason": "stop"
            }
        ],
        "usage": {
            "prompt_tokens": len(str(messages)),
            "completion_tokens": len(response_text),
            "total_tokens": len(str(messages)) + len(response_text)
        }
    }


@app.route('/v1/chat/completions', methods=['POST'])
def chat_completions():
    """模拟chat completions接口"""
    data = request.json
    model = data.get("model", "glm-4.7")
    messages = data.get("messages", [])
    max_tokens = data.get("max_tokens", 4096)

    # 检查是否有工具调用
    tools = data.get("tools", [])
    if tools:
        # 模拟工具调用响应
        tool_response = {
            "id": f"chatcmpl-{int(time.time())}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": "",
                        "tool_calls": [
                            {
                                "id": f"call_{int(time.time())}",
                                "type": "function",
                                "function": {
                                    "name": tools[0].get("function", {}).get("name", "tool"),
                                    "arguments": json.dumps({
                                        "result": "工具调用成功！这是一个模拟响应。"
                                    }, ensure_ascii=False)
                                }
                            }
                        ]
                    },
                    "finish_reason": "tool_calls"
                }
            ],
            "usage": {
                "prompt_tokens": 100,
                "completion_tokens": 50,
                "total_tokens": 150
            }
        }
        return jsonify(tool_response)

    response = create_mock_response(model, messages, max_tokens)
    return jsonify(response)


@app.route('/v1/models', methods=['GET'])
def list_models():
    """模拟模型列表接口"""
    return jsonify({
        "object": "list",
        "data": [
            {
                "id": "glm-4.7",
                "object": "model",
                "created": 1234567890,
                "owned_by": "zhipu"
            },
            {
                "id": "glm-4.7-tools",
                "object": "model",
                "created": 1234567890,
                "owned_by": "zhipu"
            }
        ]
    })


@app.route('/health', methods=['GET'])
def health():
    """健康检查"""
    return jsonify({"status": "ok"})


if __name__ == '__main__':
    print("=" * 60)
    print("  模拟GLM后端服务器")
    print("  用于测试代理服务器功能")
    print("=" * 60)
    print("\n启动地址: http://localhost:8000")
    print("按 Ctrl+C 停止服务器\n")
    app.run(host='0.0.0.0', port=8000, debug=False)
