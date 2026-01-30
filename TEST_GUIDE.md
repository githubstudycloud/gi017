# GLM代理服务器测试指南

本文档提供了详细的测试说明和示例。

## 测试前准备

### 1. 启动GLM代理服务器

```bash
# Windows
start.bat

# Linux/Mac
./start.sh
```

### 2. 确认服务运行正常

访问 http://localhost:5000，应该能看到Web管理界面。

## 测试方法

### 方法一：运行完整测试套件

```bash
# 运行所有测试
python test_api.py

# 指定服务器地址
python test_api.py http://localhost:5000
```

测试套件包含：
- ✅ 健康检查
- ✅ 模型列表
- ✅ OpenAI简单对话
- ✅ OpenAI多轮对话
- ✅ OpenAI工具调用
- ✅ Claude简单对话
- ✅ Claude工具调用
- ✅ Claude复杂场景
- ✅ 增强工具接口
- ✅ OpenAI流式响应

### 方法二：运行分类示例

```bash
# Windows
run_examples.bat

# Linux/Mac
chmod +x run_examples.sh
./run_examples.sh
```

### 方法三：单独运行特定示例

```bash
# OpenAI格式示例
python examples/openai_example.py

# Claude Code格式示例
python examples/claude_example.py

# 增强工具接口示例
python examples/enhanced_tools_example.py
```

## 测试场景说明

### 1. OpenAI格式测试

#### 简单对话
```json
{
  "model": "glm-4.7",
  "messages": [
    {"role": "system", "content": "你是一个AI助手"},
    {"role": "user", "content": "你好"}
  ]
}
```

#### 多轮对话
```json
{
  "model": "glm-4.7",
  "messages": [
    {"role": "user", "content": "什么是Python？"},
    {"role": "assistant", "content": "Python是一种编程语言"},
    {"role": "user", "content": "它有哪些特点？"}
  ]
}
```

#### 工具调用
```json
{
  "model": "glm-4.7",
  "messages": [
    {"role": "user", "content": "帮我计算 123 * 456"}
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
            "expression": {"type": "string"}
          },
          "required": ["expression"]
        }
      }
    }
  ]
}
```

### 2. Claude Code格式测试

#### 简单对话
```json
{
  "model": "glm-4.7",
  "system": "你是一个专业的编程助手",
  "messages": [
    {"role": "user", "content": "什么是API？"}
  ],
  "max_tokens": 4096
}
```

#### 工具调用
```json
{
  "model": "glm-4.7",
  "system": "你是一个智能助手",
  "messages": [
    {"role": "user", "content": "搜索最新Python版本"}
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
```

### 3. 增强工具接口测试

此接口会自动注入配置文件中的工具，无需手动指定。

```json
{
  "model": "glm-4.7",
  "messages": [
    {"role": "user", "content": "帮我开发一个待办应用"}
  ]
}
```

## 使用cURL测试

### OpenAI格式
```bash
curl -X POST http://localhost:5000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-4.7",
    "messages": [{"role": "user", "content": "你好"}]
  }'
```

### Claude Code格式
```bash
curl -X POST http://localhost:5000/v1/claude/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-4.7",
    "system": "你是一个助手",
    "messages": [{"role": "user", "content": "你好"}]
  }'
```

### 增强工具接口
```bash
curl -X POST http://localhost:5000/v1/tools/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-4.7",
    "messages": [{"role": "user", "content": "你好"}]
  }'
```

## 常见问题

### 1. 连接失败
**错误**: `Connection refused`

**解决**:
- 确认代理服务器已启动
- 检查端口是否被占用
- 确认防火墙设置

### 2. 后端服务器不可达
**错误**: `没有可用的后端服务器`

**解决**:
- 检查config/config.json中的服务器配置
- 确认GLM服务器正在运行
- 测试后端服务器连接: `curl http://localhost:8000/health`

### 3. API密钥错误
**错误**: `Authentication failed`

**解决**:
- 更新config/config.json中的api_key字段
- 通过Web界面更新服务器配置

### 4. 格式转换失败
**错误**: `不支持的请求格式`

**解决**:
- 检查请求体格式是否正确
- 参考本文档中的请求示例
- 查看logs/proxy.log日志文件

## 性能测试

### 压力测试
```bash
# 安装Apache Bench
# 然后运行
ab -n 100 -c 10 http://localhost:5000/health
```

### 响应时间测试
```bash
# 使用time命令
time curl -X POST http://localhost:5000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"glm-4.7","messages":[{"role":"user","content":"测试"}]}'
```

## 日志查看

```bash
# 查看代理服务器日志
tail -f logs/proxy.log

# 查看最后100行
tail -n 100 logs/proxy.log
```

## 测试检查清单

- [ ] 服务器正常启动
- [ ] Web管理界面可访问
- [ ] 健康检查通过
- [ ] 能获取模型列表
- [ ] OpenAI格式简单对话成功
- [ ] OpenAI格式多轮对话成功
- [ ] OpenAI格式工具调用成功
- [ ] Claude Code格式简单对话成功
- [ ] Claude Code格式工具调用成功
- [ ] 增强工具接口自动注入成功
- [ ] 流式响应正常
- [ ] 格式转换正确
- [ ] 配置更新生效

## 下一步

测试通过后，你可以：

1. **配置更多服务器**: 通过Web界面添加多个GLM服务器
2. **配置工具映射**: 添加常用的工具定义
3. **集成到应用**: 使用你的应用调用代理服务器
4. **监控性能**: 查看日志和响应时间
5. **优化配置**: 根据实际需求调整参数

## 技术支持

如有问题，请：
1. 查看 `logs/proxy.log` 日志文件
2. 检查 `config/config.json` 配置
3. 访问 Web 管理界面检查状态
