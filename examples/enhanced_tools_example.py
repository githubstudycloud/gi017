"""增强工具接口示例 - 自动注入配置的工具"""
import requests
import json


def test_auto_tools_injection():
    """自动工具注入示例"""
    print("\n=== 增强工具接口 - 自动工具注入 ===\n")

    url = "http://localhost:5000/v1/tools/chat/completions"

    # 这个请求不需要提供tools参数，会自动从配置中注入
    payload = {
        "model": "glm-4.7",
        "messages": [
            {
                "role": "system",
                "content": "你是一个智能助手，可以帮助用户完成各种任务。"
            },
            {
                "role": "user",
                "content": "帮我分析一下这个需求：我想开发一个待办事项应用"
            }
        ],
        "temperature": 0.7,
        "max_tokens": 1500
    }

    print("请求数据:")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("\n💡 注意：此接口会自动从配置文件中读取并注入工具映射\n")
    print("发送请求...\n")

    try:
        response = requests.post(url, json=payload)
        print(f"状态码: {response.status_code}")
        print("\n响应数据:")
        print(json.dumps(response.json(), ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"错误: {e}")


def test_custom_tools_with_auto():
    """自定义工具 + 自动注入混合示例"""
    print("\n=== 增强工具接口 - 自定义工具 + 自动注入 ===\n")

    url = "http://localhost:5000/v1/tools/chat/completions"

    # 可以在请求中提供额外的工具
    payload = {
        "model": "glm-4.7",
        "messages": [
            {
                "role": "user",
                "content": "帮我写一个Python函数来计算斐波那契数列"
            }
        ],
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": "code_executor",
                    "description": "执行并验证代码",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "code": {
                                "type": "string",
                                "description": "要执行的代码"
                            },
                            "language": {
                                "type": "string",
                                "description": "编程语言"
                            }
                        },
                        "required": ["code"]
                    }
                }
            }
        ],
        "temperature": 0.5,
        "max_tokens": 2000
    }

    print("请求数据:")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("\n💡 注意：请求中的工具会与配置文件中的工具合并\n")
    print("发送请求...\n")

    try:
        response = requests.post(url, json=payload)
        print(f"状态码: {response.status_code}")
        print("\n响应数据:")
        print(json.dumps(response.json(), ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"错误: {e}")


def test_multi_scenario():
    """多场景测试"""
    print("\n=== 增强工具接口 - 多场景测试 ===\n")

    url = "http://localhost:5000/v1/tools/chat/completions"

    scenarios = [
        {
            "name": "代码审查",
            "messages": [
                {
                    "role": "user",
                    "content": "请审查这段Python代码并给出改进建议：\n\ndef calc(a,b):\n    return a+b"
                }
            ]
        },
        {
            "name": "技术解释",
            "messages": [
                {
                    "role": "user",
                    "content": "请解释什么是RESTful API？"
                }
            ]
        },
        {
            "name": "问题解决",
            "messages": [
                {
                    "role": "user",
                    "content": "我的Python程序报错：NameError: name 'x' is not defined，如何解决？"
                }
            ]
        }
    ]

    for scenario in scenarios:
        print(f"\n{'='*20} {scenario['name']} {'='*20}\n")

        payload = {
            "model": "glm-4.7",
            "messages": scenario['messages'],
            "temperature": 0.7,
            "max_tokens": 1000
        }

        try:
            response = requests.post(url, json=payload, timeout=30)
            print(f"状态码: {response.status_code}")

            if response.status_code == 200:
                result = response.json()
                # 只打印消息内容
                if 'choices' in result and len(result['choices']) > 0:
                    content = result['choices'][0].get('message', {}).get('content', '')
                    print(f"响应: {content[:200]}...")
                elif 'content' in result:
                    # Claude格式
                    for item in result['content']:
                        if item.get('type') == 'text':
                            print(f"响应: {item.get('text', '')[:200]}...")
                            break
        except Exception as e:
            print(f"错误: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("增强工具接口示例集")
    print("=" * 60)

    # 运行所有示例
    test_auto_tools_injection()
    test_custom_tools_with_auto()
    test_multi_scenario()

    print("\n" + "=" * 60)
    print("所有示例执行完毕！")
    print("=" * 60)
