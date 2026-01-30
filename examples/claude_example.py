"""Claude Code格式请求示例"""
import requests
import json


def test_claude_simple():
    """简单对话示例"""
    print("\n=== Claude Code格式 - 简单对话 ===\n")

    url = "http://localhost:5000/v1/claude/chat/completions"

    payload = {
        "model": "glm-4.7",
        "system": "你是一个专业的编程助手，擅长解释技术概念。",
        "messages": [
            {
                "role": "user",
                "content": "请解释一下什么是API？"
            }
        ],
        "max_tokens": 4096,
        "temperature": 0.7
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


def test_claude_with_tools():
    """工具调用示例"""
    print("\n=== Claude Code格式 - 工具调用 ===\n")

    url = "http://localhost:5000/v1/claude/chat/completions"

    payload = {
        "model": "glm-4.7",
        "system": "你是一个智能助手，可以使用各种工具帮助用户完成任务。",
        "messages": [
            {
                "role": "user",
                "content": "帮我搜索一下最新的Python版本信息"
            }
        ],
        "tools": [
            {
                "name": "web_search",
                "description": "在网络上搜索信息",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "搜索查询内容"
                        },
                        "num_results": {
                            "type": "integer",
                            "description": "返回结果数量",
                            "default": 5
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "computer_use",
                "description": "执行计算机操作",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "description": "要执行的操作类型"
                        },
                        "parameters": {
                            "type": "object",
                            "description": "操作参数"
                        }
                    },
                    "required": ["action"]
                }
            }
        ],
        "max_tokens": 4096,
        "temperature": 0.5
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


def test_claude_code_complex():
    """代码助手复杂场景示例"""
    print("\n=== Claude Code格式 - 代码助手场景 ===\n")

    url = "http://localhost:5000/v1/claude/chat/completions"

    payload = {
        "model": "glm-4.7",
        "system": "你是一个资深的软件工程师和代码审查专家。你可以帮助用户编写代码、调试问题、优化性能，并解释复杂的技术概念。",
        "messages": [
            {
                "role": "user",
                "content": "我需要实现一个二叉树的中序遍历，你能帮我吗？"
            },
            {
                "role": "assistant",
                "content": "当然可以！中序遍历是二叉树遍历的一种方式，遍历顺序是：左子树 -> 根节点 -> 右子树。\n\n以下是Python实现：\n\n```python\nclass TreeNode:\n    def __init__(self, val=0, left=None, right=None):\n        self.val = val\n        self.left = left\n        self.right = right\n\ndef inorder_traversal(root):\n    result = []\n    \n    def traverse(node):\n        if node is None:\n            return\n        traverse(node.left)\n        result.append(node.val)\n        traverse(node.right)\n    \n    traverse(root)\n    return result\n```\n\n使用示例：\n```python\n# 构建二叉树\n#     1\n#    / \\\n#   2   3\n#  / \\\n# 4   5\n\nroot = TreeNode(1)\nroot.left = TreeNode(2)\nroot.right = TreeNode(3)\nroot.left.left = TreeNode(4)\nroot.left.right = TreeNode(5)\n\nprint(inorder_traversal(root))  # 输出: [4, 2, 5, 1, 3]\n```"
            },
            {
                "role": "user",
                "content": "很好！能解释一下时间复杂度和空间复杂度吗？另外有迭代的实现方式吗？"
            }
        ],
        "max_tokens": 4096,
        "temperature": 0.6,
        "top_p": 0.9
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


def test_claude_with_streaming():
    """流式响应示例"""
    print("\n=== Claude Code格式 - 流式响应 ===\n")

    url = "http://localhost:5000/v1/claude/chat/completions"

    payload = {
        "model": "glm-4.7",
        "system": "你是一个有帮助的助手。",
        "messages": [
            {
                "role": "user",
                "content": "请写一首关于编程的诗"
            }
        ],
        "max_tokens": 500,
        "stream": True
    }

    print("请求数据:")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("\n发送请求...\n")

    try:
        response = requests.post(url, json=payload, stream=True)
        print(f"状态码: {response.status_code}")
        print("\n流式响应数据:")

        for line in response.iter_lines():
            if line:
                print(line.decode('utf-8'))

    except Exception as e:
        print(f"错误: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("Claude Code格式请求示例集")
    print("=" * 60)

    # 运行所有示例
    test_claude_simple()
    test_claude_with_tools()
    test_claude_code_complex()
    test_claude_with_streaming()

    print("\n" + "=" * 60)
    print("所有示例执行完毕！")
    print("=" * 60)
