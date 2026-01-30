"""OpenAI格式请求示例"""
import requests
import json


def test_openai_simple():
    """简单对话示例"""
    print("\n=== OpenAI格式 - 简单对话 ===\n")

    url = "http://localhost:5000/v1/chat/completions"

    payload = {
        "model": "glm-4.7",
        "messages": [
            {
                "role": "system",
                "content": "你是一个专业的AI助手。"
            },
            {
                "role": "user",
                "content": "你好！请介绍一下自己。"
            }
        ],
        "temperature": 0.7,
        "max_tokens": 500
    }

    print("请求数据:")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("\n发送请求...\n")

    try:
        response = requests.post(url, json=payload)
        print(f"状态码: {response.status_code}")
        print("\n响应数据:")
        print(json.dumps(response.json(), ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"错误: {e}")


def test_openai_with_tools():
    """工具调用示例"""
    print("\n=== OpenAI格式 - 工具调用 ===\n")

    url = "http://localhost:5000/v1/chat/completions"

    payload = {
        "model": "glm-4.7",
        "messages": [
            {
                "role": "system",
                "content": "你是一个智能助手，可以使用工具帮助用户。"
            },
            {
                "role": "user",
                "content": "帮我计算 123 * 456"
            }
        ],
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": "calculator",
                    "description": "执行数学计算",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "expression": {
                                "type": "string",
                                "description": "要计算的数学表达式"
                            }
                        },
                        "required": ["expression"]
                    }
                }
            }
        ],
        "temperature": 0.3,
        "max_tokens": 1000
    }

    print("请求数据:")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("\n发送请求...\n")

    try:
        response = requests.post(url, json=payload)
        print(f"状态码: {response.status_code}")
        print("\n响应数据:")
        print(json.dumps(response.json(), ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"错误: {e}")


def test_openai_multi_turn():
    """多轮对话示例"""
    print("\n=== OpenAI格式 - 多轮对话 ===\n")

    url = "http://localhost:5000/v1/chat/completions"

    payload = {
        "model": "glm-4.7",
        "messages": [
            {
                "role": "user",
                "content": "什么是Python？"
            },
            {
                "role": "assistant",
                "content": "Python是一种高级编程语言，以其简洁易读的语法而闻名。"
            },
            {
                "role": "user",
                "content": "它有哪些主要应用领域？"
            }
        ],
        "temperature": 0.8,
        "max_tokens": 800
    }

    print("请求数据:")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("\n发送请求...\n")

    try:
        response = requests.post(url, json=payload)
        print(f"状态码: {response.status_code}")
        print("\n响应数据:")
        print(json.dumps(response.json(), ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"错误: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("OpenAI格式请求示例集")
    print("=" * 60)

    # 运行所有示例
    test_openai_simple()
    test_openai_with_tools()
    test_openai_multi_turn()

    print("\n" + "=" * 60)
    print("所有示例执行完毕！")
    print("=" * 60)
