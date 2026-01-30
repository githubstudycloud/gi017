"""配置管理模块"""
import json
import os
from typing import Dict, List, Any
from pathlib import Path

class ConfigManager:
    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), 'config.json')
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            "proxy_servers": [
                {
                    "id": "glm4-main",
                    "name": "GLM4.7 主服务器",
                    "url": "http://localhost:8000",
                    "api_key": "your-api-key",
                    "models": ["glm-4.7", "glm-4.7-tools"],
                    "enabled": True
                }
            ],
            "tool_mappings": [
                {
                    "name": "computer_use",
                    "description": "计算机控制工具集",
                    "enabled": True
                }
            ],
            "proxy_port": 5000,
            "log_level": "INFO"
        }

    def save_config(self) -> bool:
        """保存配置到文件"""
        try:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存配置失败: {e}")
            return False

    def get_proxy_servers(self) -> List[Dict[str, Any]]:
        """获取所有代理服务器配置"""
        return self.config.get("proxy_servers", [])

    def get_enabled_servers(self) -> List[Dict[str, Any]]:
        """获取启用的代理服务器"""
        return [s for s in self.config.get("proxy_servers", []) if s.get("enabled", False)]

    def add_proxy_server(self, server: Dict[str, Any]) -> bool:
        """添加新的代理服务器"""
        try:
            self.config["proxy_servers"].append(server)
            return self.save_config()
        except Exception as e:
            print(f"添加服务器失败: {e}")
            return False

    def update_proxy_server(self, server_id: str, updated_server: Dict[str, Any]) -> bool:
        """更新代理服务器配置"""
        try:
            servers = self.config.get("proxy_servers", [])
            for i, server in enumerate(servers):
                if server.get("id") == server_id:
                    servers[i] = updated_server
                    return self.save_config()
            return False
        except Exception as e:
            print(f"更新服务器失败: {e}")
            return False

    def delete_proxy_server(self, server_id: str) -> bool:
        """删除代理服务器"""
        try:
            servers = self.config.get("proxy_servers", [])
            self.config["proxy_servers"] = [s for s in servers if s.get("id") != server_id]
            return self.save_config()
        except Exception as e:
            print(f"删除服务器失败: {e}")
            return False

    def get_tool_mappings(self) -> List[Dict[str, Any]]:
        """获取工具映射配置"""
        return self.config.get("tool_mappings", [])

    def add_tool_mapping(self, tool: Dict[str, Any]) -> bool:
        """添加工具映射"""
        try:
            self.config["tool_mappings"].append(tool)
            return self.save_config()
        except Exception as e:
            print(f"添加工具映射失败: {e}")
            return False

    def update_tool_mapping(self, tool_name: str, updated_tool: Dict[str, Any]) -> bool:
        """更新工具映射"""
        try:
            tools = self.config.get("tool_mappings", [])
            for i, tool in enumerate(tools):
                if tool.get("name") == tool_name:
                    tools[i] = updated_tool
                    return self.save_config()
            return False
        except Exception as e:
            print(f"更新工具映射失败: {e}")
            return False

    def delete_tool_mapping(self, tool_name: str) -> bool:
        """删除工具映射"""
        try:
            tools = self.config.get("tool_mappings", [])
            self.config["tool_mappings"] = [t for t in tools if t.get("name") != tool_name]
            return self.save_config()
        except Exception as e:
            print(f"删除工具映射失败: {e}")
            return False

    def get_proxy_port(self) -> int:
        """获取代理端口"""
        return self.config.get("proxy_port", 5000)

    def get_log_level(self) -> str:
        """获取日志级别"""
        return self.config.get("log_level", "INFO")
