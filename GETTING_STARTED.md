# GLM代理服务器 - 新手入门指南

欢迎使用GLM代理服务器！本指南将帮助你从零开始快速上手。

## 目录

1. [项目介绍](#项目介绍)
2. [环境准备](#环境准备)
3. [快速安装](#快速安装)
4. [基本使用](#基本使用)
5. [API使用示例](#api使用示例)
6. [常见问题](#常见问题)
7. [进阶配置](#进阶配置)

## 项目介绍

GLM代理服务器是一个功能强大的中间代理服务，它可以：

- ✅ **统一接口**：将OpenAI和Claude Code两种不同风格的API统一到一个代理服务
- ✅ **格式转换**：自动在OpenAI格式和Claude格式之间转换
- ✅ **多服务器管理**：支持配置多个GLM模型服务器，统一管理
- ✅ **工具增强**：自动注入配置的工具映射，让模型支持更多功能
- ✅ **Web管理**：提供可视化界面管理配置

### 支持的三种API接口

| 接口 | 端点 | 说明 |
|------|------|------|
| OpenAI兼容 | `/v1/chat/completions` | 标准OpenAI格式，完全兼容现有SDK |
| Claude风格 | `/v1/claude/chat/completions` | Claude Code专用格式 |
| 增强工具 | `/v1/tools/chat/completions` | 自动注入工具映射 |

## 环境准备

### 系统要求

- Python 3.7 或更高版本
- Windows / Linux / macOS 均可运行

### 检查Python版本

```bash
python --version
# 或
python3 --version
```

## 快速安装

### 步骤1：获取项目

如果你有项目文件，确保目录结构如下：

```
glm-proxy/
├── app.py                    # 主程序
├── config_manager.py         # 配置管理
├── request_transformer.py    # 请求转换
├── proxy_service.py          # 代理服务
├── config/
│   └── config.json          # 配置文件
├── requirements.txt         # 依赖列表
└── start.bat                # 启动脚本（Windows）
```

### 步骤2：安装依赖

```bash
cd glm-proxy
pip install -r requirements.txt
```

### 步骤3：配置服务器

编辑 `config/config.json` 文件，修改后端服务器地址：

```json
{
  "proxy_servers": [
    {
      "id": "glm4-main",
      "name": "GLM4.7 服务器",
      "url": "http://你的服务器地址:端口",
      "api_key": "你的API密钥",
      "models": ["glm-4.7"],
      "enabled": true
    }
  ],
  "proxy_port": 5000
}
```

### 步骤4：启动服务

**Windows：**
```bash
start.bat
```

**Linux/Mac：**
```bash
python3 app.py
```

看到以下输出表示启动成功：

```
启动GLM代理服务器，端口: 5000
Web管理界面: http://localhost:5000
```

## 基本使用

### 方法一：通过Web界面管理

1. 打开浏览器访问 `http://localhost:5000`
2. 在"服务器配置"标签页添加你的GLM服务器
3. 在"工具映射"标签页配置可用的工具
4. 在"API文档"标签页查看接口说明

### 方法二：通过API调用

#### Python示例

```python
import requests

# OpenAI格式调用
response = requests.post(
    "http://localhost:5000/v1/chat/completions",
    json={
        "model": "glm-4.7",
        "messages": [
            {"role": "user", "content": "你好，请介绍一下你自己"}
        ]
    }
)

print(response.json())
```

#### cURL示例

```bash
curl -X POST http://localhost:5000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"glm-4.7","messages":[{"role":"user","content":"你好"}]}'
```

## API使用示例

### 1. OpenAI格式 - 简单对话

```python
import requests

response = requests.post(
    "http://localhost:5000/v1/chat/completions",
    json={
        "model": "glm-4.7",
        "messages": [
            {"role": "system", "content": "你是一个有帮助的助手"},
            {"role": "user", "content": "什么是Python？"}
        ],
        "temperature": 0.7,
        "max_tokens": 500
    }
)

result = response.json()
print(result['choices'][0]['message']['content'])
```

### 2. OpenAI格式 - 多轮对话

```python
response = requests.post(
    "http://localhost:5000/v1/chat/completions",
    json={
        "model": "glm-4.7",
        "messages": [
            {"role": "user", "content": "什么是机器学习？"},
            {"role": "assistant", "content": "机器学习是AI的一个分支。"},
            {"role": "user", "content": "能举个例子吗？"}
        ]
    }
)
```

### 3. OpenAI格式 - 工具调用

```python
response = requests.post(
    "http://localhost:5000/v1/chat/completions",
    json={
        "model": "glm-4.7",
        "messages": [
            {"role": "user", "content": "帮我查一下北京今天的天气"}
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
)
```

### 4. Claude Code格式

```python
response = requests.post(
    "http://localhost:5000/v1/claude/chat/completions",
    json={
        "model": "glm-4.7",
        "system": "你是一个专业的编程助手",
        "messages": [
            {"role": "user", "content": "请解释什么是递归"}
        ],
        "max_tokens": 4096
    }
)
```

### 5. 增强工具接口（自动注入工具）

```python
# 这个接口会自动使用配置文件中的工具，无需手动传递tools参数
response = requests.post(
    "http://localhost:5000/v1/tools/chat/completions",
    json={
        "model": "glm-4.7",
        "messages": [
            {"role": "user", "content": "帮我写一个快速排序算法"}
        ]
    }
)
```

## 常见问题

### Q1: 启动时提示端口被占用

**错误信息：** `Address already in use`

**解决方法：**
修改 `config/config.json` 中的 `proxy_port` 为其他端口，如 5001

```json
{
  "proxy_port": 5001
}
```

### Q2: 连接后端服务器失败

**错误信息：** `Cannot connect to host`

**解决方法：**
1. 确认后端GLM服务器正在运行
2. 检查 `config.json` 中的 `url` 是否正确
3. 测试后端连接：`curl http://你的后端地址/health`

### Q3: API密钥错误

**错误信息：** `Authentication failed`

**解决方法：**
更新 `config.json` 中的 `api_key` 字段为正确的密钥

### Q4: 没有可用的后端服务器

**错误信息：** `没有可用的后端服务器`

**解决方法：**
1. 确认至少配置了一个服务器
2. 确认服务器的 `enabled` 字段为 `true`
3. 通过Web界面检查服务器状态

### Q5: 格式转换失败

**错误信息：** `不支持的请求格式`

**解决方法：**
检查请求体格式是否符合OpenAI或Claude格式规范，参考本文档中的示例

## 进阶配置

### 添加多个服务器

通过Web界面或直接编辑配置文件：

```json
{
  "proxy_servers": [
    {
      "id": "server1",
      "name": "主服务器",
      "url": "http://server1:8000",
      "enabled": true
    },
    {
      "id": "server2",
      "name": "备用服务器",
      "url": "http://server2:8000",
      "enabled": true
    }
  ]
}
```

### 配置工具映射

在Web界面的"工具映射"标签页添加：

```json
{
  "name": "web_search",
  "description": "网络搜索工具",
  "enabled": true
}
```

### 日志级别配置

修改 `config.json` 中的 `log_level`：

```json
{
  "log_level": "DEBUG"  // 可选: DEBUG, INFO, WARNING, ERROR
}
```

日志文件保存在 `logs/proxy.log`

## 运行测试

项目提供了完整的测试套件，方便你验证功能：

### 快速测试（推荐）

```bash
python run_full_test.py
```

这个命令会：
1. 自动启动模拟后端服务器
2. 运行所有测试用例
3. 生成测试报告

### 测试单个格式

```bash
# OpenAI格式示例
python examples/openai_example.py

# Claude格式示例
python examples/claude_example.py

# 增强工具接口示例
python examples/enhanced_tools_example.py
```

## 下一步

现在你已经掌握了基本用法，可以：

1. 集成到你的应用程序中
2. 配置更多后端服务器实现负载均衡
3. 添加自定义工具映射
4. 查看完整的 [API文档](TEST_GUIDE.md)

## 获取帮助

- 查看详细测试指南：[TEST_GUIDE.md](TEST_GUIDE.md)
- 查看项目文档：[README.md](README.md)
- 查看日志文件：`logs/proxy.log`

祝你使用愉快！🎉
