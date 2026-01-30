# GLM代理服务器

一个功能强大的GLM模型代理服务器，支持OpenAI和Claude Code双格式请求，可以接入多个GLM模型服务器并统一管理。

## 功能特性

- ✅ **多格式支持**：同时支持OpenAI和Claude Code风格的请求格式
- ✅ **多服务器代理**：支持配置多个后端GLM服务器
- ✅ **智能转换**：自动在不同格式之间进行转换
- ✅ **工具增强**：自动注入配置的工具映射
- ✅ **Web管理界面**：可视化管理服务器和工具配置
- ✅ **热更新**：无需重启即可更新配置

## 项目结构

```
glm-proxy/
├── app.py                  # 主应用文件
├── config_manager.py       # 配置管理模块
├── request_transformer.py  # 请求转换器
├── proxy_service.py        # 代理服务
├── config/
│   └── config.json         # 配置文件
├── templates/
│   └── index.html          # Web管理界面
├── logs/                   # 日志目录
├── requirements.txt        # 依赖文件
├── start.bat              # Windows启动脚本
└── start.sh               # Linux/Mac启动脚本
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置服务器

编辑 `config/config.json` 文件，添加你的GLM服务器信息：

```json
{
  "proxy_servers": [
    {
      "id": "glm4-main",
      "name": "GLM4.7 主服务器",
      "url": "http://localhost:8000",
      "api_key": "your-api-key",
      "models": ["glm-4.7", "glm-4.7-tools"],
      "enabled": true
    }
  ],
  "proxy_port": 5000
}
```

### 3. 启动服务

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

或直接运行：
```bash
python app.py
```

### 4. 访问管理界面

打开浏览器访问：`http://localhost:5000`

## API接口

### 1. OpenAI兼容接口

标准的OpenAI格式，完全兼容OpenAI SDK。

**端点:** `POST /v1/chat/completions`

**请求示例:**
```json
{
  "model": "glm-4.7",
  "messages": [
    {"role": "system", "content": "你是一个有用的助手。"},
    {"role": "user", "content": "你好！"}
  ]
}
```

### 2. Claude Code风格接口

专用于Claude Code风格的请求。

**端点:** `POST /v1/claude/chat/completions`

**请求示例:**
```json
{
  "model": "glm-4.7",
  "system": "你是一个有用的助手。",
  "messages": [
    {"role": "user", "content": "你好！"}
  ]
}
```

### 3. 增强工具调用接口

自动注入配置的工具映射。

**端点:** `POST /v1/tools/chat/completions`

**特点:**
- 自动从配置中读取启用的工具
- 无需手动传递tools参数
- 支持工具调用自动转换

### 4. 其他接口

- `GET /v1/models` - 获取可用模型列表
- `GET /health` - 健康检查
- `GET /api/config/servers` - 获取服务器配置
- `POST /api/config/servers` - 添加服务器
- `DELETE /api/config/servers/{id}` - 删除服务器

## 配置说明

### 服务器配置

```json
{
  "proxy_servers": [
    {
      "id": "唯一标识符",
      "name": "服务器名称",
      "url": "服务器地址",
      "api_key": "API密钥",
      "models": ["支持的模型列表"],
      "enabled": true
    }
  ]
}
```

### 工具映射配置

```json
{
  "tool_mappings": [
    {
      "name": "工具名称",
      "description": "工具描述",
      "enabled": true
    }
  ]
}
```

## 使用示例

### Python示例

```python
import requests

# OpenAI格式
response = requests.post(
    "http://localhost:5000/v1/chat/completions",
    json={
        "model": "glm-4.7",
        "messages": [
            {"role": "user", "content": "你好！"}
        ]
    }
)

print(response.json())
```

### cURL示例

```bash
# OpenAI格式
curl -X POST http://localhost:5000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-4.7",
    "messages": [{"role": "user", "content": "你好！"}]
  }'

# Claude格式
curl -X POST http://localhost:5000/v1/claude/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-4.7",
    "system": "你是一个有用的助手",
    "messages": [{"role": "user", "content": "你好！"}]
  }'
```

## 技术架构

- **Flask**: Web框架
- **aiohttp**: 异步HTTP客户端
- **asyncio**: 异步IO支持

## 日志

日志文件保存在 `logs/proxy.log`

## 注意事项

1. 确保后端GLM服务器正常运行
2. API密钥需要正确配置
3. 服务器地址需要可访问
4. 建议在生产环境中关闭debug模式

## 许可证

MIT License
