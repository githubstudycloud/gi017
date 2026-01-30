"""完整测试脚本 - 包含模拟后端"""
import subprocess
import time
import sys
import io
import requests
import json
import os

# 修复Windows编码问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def print_section(title):
    """打印分节标题"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def start_mock_backend():
    """启动模拟后端"""
    print("\n启动模拟GLM后端服务器...")
    backend = subprocess.Popen(
        [sys.executable, "mock_backend.py"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(2)
    return backend


def wait_for_server(url, timeout=10):
    """等待服务器就绪"""
    start = time.time()
    while time.time() - start < timeout:
        try:
            response = requests.get(url, timeout=1)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(0.5)
    return False


def run_test(base_url, test_name, endpoint, data, expected_status=200):
    """运行单个测试"""
    print(f"\n>>> 测试: {test_name}")
    print(f"    端点: {endpoint}")

    url = f"{base_url}{endpoint}"
    try:
        response = requests.post(url, json=data, timeout=30)
        status = "✅ PASS" if response.status_code == expected_status else "❌ FAIL"

        print(f"    状态: {status} (HTTP {response.status_code})")

        if response.status_code == 200:
            try:
                result = response.json()
                # 检查响应结构
                if 'choices' in result and len(result['choices']) > 0:
                    content = result['choices'][0].get('message', {}).get('content', '')
                    print(f"    响应: {content[:80]}...")
                elif 'content' in result:
                    # Claude格式
                    for item in result['content']:
                        if item.get('type') == 'text':
                            print(f"    响应: {item.get('text', '')[:80]}...")
                            break
            except:
                pass

        return response.status_code == expected_status
    except Exception as e:
        print(f"    状态: ❌ FAIL - {str(e)}")
        return False


def main():
    print("\n" + "🚀" * 35)
    print("  GLM代理服务器完整功能测试")
    print("🚀" * 35)

    # 启动模拟后端
    backend = start_mock_backend()

    try:
        # 等待模拟后端就绪
        print_section("等待后端服务器就绪")
        if wait_for_server("http://localhost:8000/health"):
            print("✓ 模拟后端已就绪")
        else:
            print("✗ 模拟后端启动失败")
            return

        # 等待代理服务器就绪
        if wait_for_server("http://localhost:5000/health"):
            print("✓ 代理服务器已就绪")
        else:
            print("✗ 代理服务器未就绪，请先启动代理服务器")
            print("  运行: python app.py")
            return

        # 开始测试
        print_section("开始功能测试")

        results = []

        # 测试1: OpenAI格式 - 简单对话
        results.append(run_test(
            "http://localhost:5000",
            "OpenAI格式 - 简单对话",
            "/v1/chat/completions",
            {
                "model": "glm-4.7",
                "messages": [
                    {"role": "system", "content": "你是一个AI助手"},
                    {"role": "user", "content": "请介绍Python语言的特点"}
                ],
                "temperature": 0.7,
                "max_tokens": 500
            }
        ))

        # 测试2: OpenAI格式 - 多轮对话
        results.append(run_test(
            "http://localhost:5000",
            "OpenAI格式 - 多轮对话",
            "/v1/chat/completions",
            {
                "model": "glm-4.7",
                "messages": [
                    {"role": "user", "content": "什么是机器学习？"},
                    {"role": "assistant", "content": "机器学习是AI的一个分支。"},
                    {"role": "user", "content": "举个例子"}
                ],
                "temperature": 0.8
            }
        ))

        # 测试3: OpenAI格式 - 工具调用
        results.append(run_test(
            "http://localhost:5000",
            "OpenAI格式 - 工具调用",
            "/v1/chat/completions",
            {
                "model": "glm-4.7",
                "messages": [
                    {"role": "user", "content": "帮我查一下今天天气"}
                ],
                "tools": [
                    {
                        "type": "function",
                        "function": {
                            "name": "get_weather",
                            "description": "获取天气信息",
                            "parameters": {
                                "type": "object",
                                "properties": {
                                    "city": {"type": "string"}
                                },
                                "required": ["city"]
                            }
                        }
                    }
                ]
            }
        ))

        # 测试4: Claude格式 - 简单对话
        results.append(run_test(
            "http://localhost:5000",
            "Claude格式 - 简单对话",
            "/v1/claude/chat/completions",
            {
                "model": "glm-4.7",
                "system": "你是一个专业的编程助手",
                "messages": [
                    {"role": "user", "content": "请解释什么是递归函数"}
                ],
                "max_tokens": 4096
            }
        ))

        # 测试5: Claude格式 - 工具调用
        results.append(run_test(
            "http://localhost:5000",
            "Claude格式 - 工具调用",
            "/v1/claude/chat/completions",
            {
                "model": "glm-4.7",
                "system": "你是一个智能助手",
                "messages": [
                    {"role": "user", "content": "帮我搜索Python最佳实践"}
                ],
                "tools": [
                    {
                        "name": "web_search",
                        "description": "网络搜索",
                        "input_schema": {
                            "type": "object",
                            "properties": {
                                "query": {"type": "string"}
                            },
                            "required": ["query"]
                        }
                    }
                ]
            }
        ))

        # 测试6: Claude格式 - 复杂场景
        results.append(run_test(
            "http://localhost:5000",
            "Claude格式 - 复杂多轮对话",
            "/v1/claude/chat/completions",
            {
                "model": "glm-4.7",
                "system": "你是一个资深的软件工程师",
                "messages": [
                    {"role": "user", "content": "帮我实现快速排序"},
                    {"role": "assistant", "content": "好的，快速排序是一种分治算法..."},
                    {"role": "user", "content": "解释一下时间复杂度"}
                ],
                "max_tokens": 4096,
                "temperature": 0.5
            }
        ))

        # 测试7: 增强工具接口
        results.append(run_test(
            "http://localhost:5000",
            "增强工具接口 - 自动工具注入",
            "/v1/tools/chat/completions",
            {
                "model": "glm-4.7",
                "messages": [
                    {"role": "user", "content": "写一个Hello World程序"}
                ]
            }
        ))

        # 测试8: 模型列表
        print("\n>>> 测试: 模型列表接口")
        try:
            response = requests.get("http://localhost:5000/v1/models", timeout=10)
            if response.status_code == 200:
                data = response.json()
                model_count = len(data.get('data', []))
                print(f"    状态: ✅ PASS - 发现 {model_count} 个模型")
                results.append(True)
            else:
                print(f"    状态: ❌ FAIL - HTTP {response.status_code}")
                results.append(False)
        except Exception as e:
            print(f"    状态: ❌ FAIL - {str(e)}")
            results.append(False)

        # 打印测试总结
        print_section("测试总结")

        passed = sum(results)
        total = len(results)

        print(f"\n  总计: {total} 个测试")
        print(f"  通过: {passed} 个")
        print(f"  失败: {total - passed} 个")
        print(f"  成功率: {(passed/total*100):.1f}%")

        if passed == total:
            print("\n  🎉 所有测试通过！")
        else:
            print(f"\n  ⚠️  {total - passed} 个测试失败")

        # 保存测试报告
        print_section("保存测试报告")

        report = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "summary": {
                "total": total,
                "passed": passed,
                "failed": total - passed,
                "success_rate": f"{(passed/total*100):.1f}%"
            },
            "tests": [
                {"name": "OpenAI简单对话", "status": "PASS" if results[0] else "FAIL"},
                {"name": "OpenAI多轮对话", "status": "PASS" if results[1] else "FAIL"},
                {"name": "OpenAI工具调用", "status": "PASS" if results[2] else "FAIL"},
                {"name": "Claude简单对话", "status": "PASS" if results[3] else "FAIL"},
                {"name": "Claude工具调用", "status": "PASS" if results[4] else "FAIL"},
                {"name": "Claude复杂场景", "status": "PASS" if results[5] else "FAIL"},
                {"name": "增强工具接口", "status": "PASS" if results[6] else "FAIL"},
                {"name": "模型列表", "status": "PASS" if results[7] else "FAIL"},
            ]
        }

        with open("test_report.json", "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        print("✓ 测试报告已保存: test_report.json")

    finally:
        # 停止模拟后端
        print_section("清理")
        print("停止模拟后端服务器...")
        backend.terminate()
        backend.wait(timeout=5)
        print("✓ 清理完成")

    print("\n" + "=" * 70)
    print("  测试完成！")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
