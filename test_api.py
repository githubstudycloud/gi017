"""GLM代理服务器API测试脚本"""
import requests
import json
import sys
import io
from typing import Dict, Any

# 修复Windows编码问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


class GLMProxyTester:
    """GLM代理服务器测试类"""

    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.session = requests.Session()

    def print_section(self, title: str):
        """打印分节标题"""
        print("\n" + "=" * 60)
        print(f"  {title}")
        print("=" * 60)

    def print_request(self, method: str, url: str, data: Dict[str, Any] = None):
        """打印请求信息"""
        print(f"\n📤 请求方法: {method}")
        print(f"📤 请求地址: {url}")
        if data:
            print(f"📤 请求数据:")
            print(json.dumps(data, ensure_ascii=False, indent=2))

    def print_response(self, response: requests.Response):
        """打印响应信息"""
        print(f"\n📥 响应状态码: {response.status_code}")
        try:
            data = response.json()
            print(f"📥 响应数据:")
            print(json.dumps(data, ensure_ascii=False, indent=2))
        except:
            print(f"📥 响应内容: {response.text[:500]}")

    def test_health_check(self):
        """测试健康检查接口"""
        self.print_section("健康检查测试")

        url = f"{self.base_url}/health"
        self.print_request("GET", url)

        try:
            response = self.session.get(url)
            self.print_response(response)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            return False

    def test_list_models(self):
        """测试模型列表接口"""
        self.print_section("模型列表测试")

        url = f"{self.base_url}/v1/models"
        self.print_request("GET", url)

        try:
            response = self.session.get(url)
            self.print_response(response)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            return False

    def test_openai_format_simple(self):
        """测试OpenAI格式 - 简单对话"""
        self.print_section("OpenAI格式测试 - 简单对话")

        url = f"{self.base_url}/v1/chat/completions"
        data = {
            "model": "glm-4.7",
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个有帮助的AI助手，专门回答技术问题。"
                },
                {
                    "role": "user",
                    "content": "请简单介绍一下Python语言的特点。"
                }
            ],
            "temperature": 0.7,
            "max_tokens": 500
        }

        self.print_request("POST", url, data)

        try:
            response = self.session.post(url, json=data)
            self.print_response(response)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            return False

    def test_openai_format_multi_turn(self):
        """测试OpenAI格式 - 多轮对话"""
        self.print_section("OpenAI格式测试 - 多轮对话")

        url = f"{self.base_url}/v1/chat/completions"
        data = {
            "model": "glm-4.7",
            "messages": [
                {"role": "user", "content": "什么是机器学习？"},
                {
                    "role": "assistant",
                    "content": "机器学习是人工智能的一个分支，它使计算机能够从数据中学习并改进。"
                },
                {"role": "user", "content": "能给我举一个具体的例子吗？"}
            ],
            "temperature": 0.8,
            "max_tokens": 800
        }

        self.print_request("POST", url, data)

        try:
            response = self.session.post(url, json=data)
            self.print_response(response)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            return False

    def test_openai_format_with_tools(self):
        """测试OpenAI格式 - 带工具调用"""
        self.print_section("OpenAI格式测试 - 工具调用")

        url = f"{self.base_url}/v1/chat/completions"
        data = {
            "model": "glm-4.7",
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个智能助手，可以使用工具来帮助用户。"
                },
                {
                    "role": "user",
                    "content": "帮我查一下今天的天气"
                }
            ],
            "tools": [
                {
                    "type": "function",
                    "function": {
                        "name": "get_weather",
                        "description": "获取指定城市的天气信息",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "city": {
                                    "type": "string",
                                    "description": "城市名称"
                                },
                                "unit": {
                                    "type": "string",
                                    "enum": ["celsius", "fahrenheit"],
                                    "description": "温度单位"
                                }
                            },
                            "required": ["city"]
                        }
                    }
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }

        self.print_request("POST", url, data)

        try:
            response = self.session.post(url, json=data)
            self.print_response(response)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            return False

    def test_claude_format_simple(self):
        """测试Claude Code格式 - 简单对话"""
        self.print_section("Claude Code格式测试 - 简单对话")

        url = f"{self.base_url}/v1/claude/chat/completions"
        data = {
            "model": "glm-4.7",
            "system": "你是一个专业的编程助手，擅长解释代码概念。",
            "messages": [
                {
                    "role": "user",
                    "content": "请解释一下什么是递归函数？"
                }
            ],
            "max_tokens": 4096,
            "temperature": 0.7
        }

        self.print_request("POST", url, data)

        try:
            response = self.session.post(url, json=data)
            self.print_response(response)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            return False

    def test_claude_format_with_tools(self):
        """测试Claude Code格式 - 带工具调用"""
        self.print_section("Claude Code格式测试 - 工具调用")

        url = f"{self.base_url}/v1/claude/chat/completions"
        data = {
            "model": "glm-4.7",
            "system": "你是一个智能助手，可以帮助用户使用各种工具。",
            "messages": [
                {
                    "role": "user",
                    "content": "帮我搜索一下Python的最佳实践"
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
                                "description": "搜索查询"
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
                                "description": "要执行的操作"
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
            "max_tokens": 4096
        }

        self.print_request("POST", url, data)

        try:
            response = self.session.post(url, json=data)
            self.print_response(response)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            return False

    def test_enhanced_tools_interface(self):
        """测试增强工具接口 - 自动注入工具"""
        self.print_section("增强工具接口测试 - 自动工具注入")

        url = f"{self.base_url}/v1/tools/chat/completions"
        data = {
            "model": "glm-4.7",
            "messages": [
                {
                    "role": "user",
                    "content": "帮我写一个Python的Hello World程序"
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }

        self.print_request("POST", url, data)
        print("\n💡 说明: 此接口会自动注入配置文件中的工具映射")

        try:
            response = self.session.post(url, json=data)
            self.print_response(response)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            return False

    def test_claude_format_complex(self):
        """测试Claude Code格式 - 复杂场景"""
        self.print_section("Claude Code格式测试 - 复杂场景")

        url = f"{self.base_url}/v1/claude/chat/completions"
        data = {
            "model": "glm-4.7",
            "system": "你是一个资深的软件工程师，可以帮助用户编写、调试和优化代码。",
            "messages": [
                {
                    "role": "user",
                    "content": "我想实现一个快速排序算法，你能帮我吗？"
                },
                {
                    "role": "assistant",
                    "content": "当然可以！快速排序是一种高效的分治排序算法。以下是Python实现：\n\ndef quicksort(arr):\n    if len(arr) <= 1:\n        return arr\n    pivot = arr[len(arr) // 2]\n    left = [x for x in arr if x < pivot]\n    middle = [x for x in arr if x == pivot]\n    right = [x for x in arr if x > pivot]\n    return quicksort(left) + middle + quicksort(right)"
                },
                {
                    "role": "user",
                    "content": "很好！能解释一下时间复杂度并给出使用示例吗？"
                }
            ],
            "max_tokens": 4096,
            "temperature": 0.5,
            "top_p": 0.9
        }

        self.print_request("POST", url, data)

        try:
            response = self.session.post(url, json=data)
            self.print_response(response)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            return False

    def test_openai_streaming(self):
        """测试OpenAI格式 - 流式响应"""
        self.print_section("OpenAI格式测试 - 流式响应")

        url = f"{self.base_url}/v1/chat/completions"
        data = {
            "model": "glm-4.7",
            "messages": [
                {"role": "user", "content": "请用一句话介绍人工智能"}
            ],
            "stream": True,
            "max_tokens": 100
        }

        self.print_request("POST", url, data)
        print("\n💡 注意: 流式响应会逐步返回数据块")

        try:
            response = self.session.post(url, json=data, stream=True)
            print(f"\n📥 响应状态码: {response.status_code}")

            if response.status_code == 200:
                print("📥 流式数据:")
                for line in response.iter_lines():
                    if line:
                        print(f"  {line.decode('utf-8')}")
                return True
            return False
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            return False

    def run_all_tests(self):
        """运行所有测试"""
        print("\n" + "🚀" * 30)
        print("  GLM代理服务器API测试套件")
        print("🚀" * 30)

        tests = [
            ("健康检查", self.test_health_check),
            ("模型列表", self.test_list_models),
            ("OpenAI简单对话", self.test_openai_format_simple),
            ("OpenAI多轮对话", self.test_openai_format_multi_turn),
            ("OpenAI工具调用", self.test_openai_format_with_tools),
            ("Claude简单对话", self.test_claude_format_simple),
            ("Claude工具调用", self.test_claude_format_with_tools),
            ("Claude复杂场景", self.test_claude_format_complex),
            ("增强工具接口", self.test_enhanced_tools_interface),
            ("OpenAI流式响应", self.test_openai_streaming),
        ]

        results = []
        for name, test_func in tests:
            try:
                result = test_func()
                results.append((name, result))
            except Exception as e:
                print(f"\n❌ 测试 '{name}' 异常: {str(e)}")
                results.append((name, False))

        # 打印测试总结
        self.print_section("测试总结")
        passed = sum(1 for _, r in results if r)
        total = len(results)

        print(f"\n总计: {total} 个测试")
        print(f"✅ 通过: {passed} 个")
        print(f"❌ 失败: {total - passed} 个")
        print(f"成功率: {(passed/total*100):.1f}%")

        print("\n详细结果:")
        for name, result in results:
            status = "✅ 通过" if result else "❌ 失败"
            print(f"  {status} - {name}")

        return passed == total


if __name__ == "__main__":
    import sys

    # 可以从命令行参数指定服务器地址
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5000"

    tester = GLMProxyTester(base_url)
    success = tester.run_all_tests()

    sys.exit(0 if success else 1)
