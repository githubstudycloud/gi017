"""GLM代理服务器主应用"""
from flask import Flask, request, jsonify, render_template
import asyncio
import logging
from typing import Dict, Any
import os

from config_manager import ConfigManager
from request_transformer import RequestTransformer
from proxy_service import ProxyService

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/proxy.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

app = Flask(__name__)
config_manager = ConfigManager()
proxy_service = ProxyService()
transformer = RequestTransformer()


def run_async(coro):
    """运行异步函数"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)


@app.route('/')
def index():
    """Web管理界面"""
    return render_template('index.html')


@app.route('/api/config/servers', methods=['GET'])
def get_servers():
    """获取所有服务器配置"""
    servers = config_manager.get_proxy_servers()
    return jsonify({"success": True, "data": servers})


@app.route('/api/config/servers', methods=['POST'])
def add_server():
    """添加服务器配置"""
    data = request.json
    required_fields = ['id', 'name', 'url', 'api_key', 'models']
    for field in required_fields:
        if field not in data:
            return jsonify({"success": False, "error": f"缺少字段: {field}"}), 400

    data['enabled'] = data.get('enabled', True)
    if config_manager.add_proxy_server(data):
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "error": "添加失败"}), 500


@app.route('/api/config/servers/<server_id>', methods=['PUT'])
def update_server(server_id):
    """更新服务器配置"""
    data = request.json
    if config_manager.update_proxy_server(server_id, data):
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "error": "更新失败"}), 500


@app.route('/api/config/servers/<server_id>', methods=['DELETE'])
def delete_server(server_id):
    """删除服务器配置"""
    if config_manager.delete_proxy_server(server_id):
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "error": "删除失败"}), 500


@app.route('/api/config/tools', methods=['GET'])
def get_tools():
    """获取所有工具映射"""
    tools = config_manager.get_tool_mappings()
    return jsonify({"success": True, "data": tools})


@app.route('/api/config/tools', methods=['POST'])
def add_tool():
    """添加工具映射"""
    data = request.json
    if 'name' not in data:
        return jsonify({"success": False, "error": "缺少工具名称"}), 400

    data['enabled'] = data.get('enabled', True)
    if config_manager.add_tool_mapping(data):
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "error": "添加失败"}), 500


@app.route('/v1/chat/completions', methods=['POST'])
def chat_completions():
    """标准OpenAI兼容接口 - 原始支持"""
    request_data = request.json

    # 检测请求格式
    request_format = transformer.detect_request_format(request_data)

    if request_format == "claude":
        # Claude格式转为OpenAI格式
        transformed_request = transformer.claude_to_openai(request_data)
    elif request_format == "openai":
        # 已经是OpenAI格式，直接使用
        transformed_request = request_data
    else:
        return jsonify({"error": "不支持的请求格式"}), 400

    # 获取可用的服务器
    enabled_servers = config_manager.get_enabled_servers()
    if not enabled_servers:
        return jsonify({"error": "没有可用的后端服务器"}), 503

    # 使用第一个可用服务器（可扩展为负载均衡）
    server = enabled_servers[0]
    server_url = server['url']
    api_key = server['api_key']

    # 转发请求
    result = run_async(proxy_service.forward_request(
        server_url, api_key, transformed_request
    ))

    if result['success']:
        response_data = result['data']
        # 确保响应是OpenAI格式
        final_response = transformer.transform_response(response_data, "openai")
        return jsonify(final_response)
    else:
        return jsonify({"error": result.get("error", "请求失败")}), 500


@app.route('/v1/claude/chat/completions', methods=['POST'])
def claude_chat_completions():
    """新接口1：Claude Code风格专用接口"""
    request_data = request.json

    # 检测请求格式
    request_format = transformer.detect_request_format(request_data)

    if request_format == "openai":
        # OpenAI格式转为Claude格式
        transformed_request = transformer.openai_to_claude(request_data)
    elif request_format == "claude":
        # 已经是Claude格式
        transformed_request = request_data
    else:
        return jsonify({"error": "不支持的请求格式"}), 400

    # 获取可用的服务器
    enabled_servers = config_manager.get_enabled_servers()
    if not enabled_servers:
        return jsonify({"error": "没有可用的后端服务器"}), 503

    server = enabled_servers[0]
    server_url = server['url']
    api_key = server['api_key']

    # 转发请求（转换为后端服务器支持的格式）
    backend_request = transformer.claude_to_openai(transformed_request)
    result = run_async(proxy_service.forward_request(
        server_url, api_key, backend_request
    ))

    if result['success']:
        response_data = result['data']
        # 转换回Claude格式
        final_response = transformer.transform_response(response_data, "claude")
        return jsonify(final_response)
    else:
        return jsonify({"error": result.get("error", "请求失败")}), 500


@app.route('/v1/tools/chat/completions', methods=['POST'])
def tools_chat_completions():
    """新接口2：增强工具调用接口"""
    request_data = request.json

    # 自动注入可用的工具映射
    tool_mappings = config_manager.get_tool_mappings()
    enabled_tools = [t for t in tool_mappings if t.get('enabled', False)]

    if enabled_tools and 'tools' not in request_data:
        # 如果请求中没有工具定义，自动添加配置的工具
        request_data['tools'] = [
            {
                "type": "function",
                "function": {
                    "name": tool['name'],
                    "description": tool.get('description', ''),
                    "parameters": tool.get('parameters', {})
                }
            }
            for tool in enabled_tools
        ]

    # 检测并转换请求格式
    request_format = transformer.detect_request_format(request_data)
    if request_format == "claude":
        transformed_request = transformer.claude_to_openai(request_data)
    else:
        transformed_request = request_data

    # 获取可用的服务器
    enabled_servers = config_manager.get_enabled_servers()
    if not enabled_servers:
        return jsonify({"error": "没有可用的后端服务器"}), 503

    server = enabled_servers[0]
    server_url = server['url']
    api_key = server['api_key']

    # 转发请求
    result = run_async(proxy_service.forward_request(
        server_url, api_key, transformed_request
    ))

    if result['success']:
        response_data = result['data']
        # 保持原始请求格式返回
        final_response = transformer.transform_response(
            response_data,
            "claude" if request_format == "claude" else "openai"
        )
        return jsonify(final_response)
    else:
        return jsonify({"error": result.get("error", "请求失败")}), 500


@app.route('/v1/models', methods=['GET'])
def list_models():
    """获取可用的模型列表"""
    enabled_servers = config_manager.get_enabled_servers()
    all_models = []

    for server in enabled_servers:
        result = run_async(proxy_service.get_model_list(
            server['url'], server['api_key']
        ))
        if result['success']:
            models = result['data'].get('data', [])
            all_models.extend(models)

    return jsonify({
        "object": "list",
        "data": all_models
    })


@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    enabled_servers = config_manager.get_enabled_servers()
    healthy_servers = []

    for server in enabled_servers:
        is_healthy = run_async(proxy_service.health_check(server['url']))
        if is_healthy:
            healthy_servers.append(server['id'])

    return jsonify({
        "status": "healthy" if healthy_servers else "unhealthy",
        "servers": healthy_servers
    })


if __name__ == '__main__':
    # 确保日志目录存在
    os.makedirs('logs', exist_ok=True)

    port = config_manager.get_proxy_port()
    log_level = config_manager.get_log_level()

    logging.getLogger().setLevel(getattr(logging, log_level))

    print(f"启动GLM代理服务器，端口: {port}")
    print(f"Web管理界面: http://localhost:{port}")
    print(f"API文档:")
    print(f"  - OpenAI兼容接口: POST http://localhost:{port}/v1/chat/completions")
    print(f"  - Claude风格接口: POST http://localhost:{port}/v1/claude/chat/completions")
    print(f"  - 增强工具接口: POST http://localhost:{port}/v1/tools/chat/completions")

    app.run(host='0.0.0.0', port=port, debug=True)
