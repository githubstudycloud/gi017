"""代理服务模块"""
import asyncio
import aiohttp
from typing import Dict, Any, Optional
import logging


class ProxyService:
    """代理服务，负责转发请求到不同的后端服务器"""

    def __init__(self, timeout: int = 30):
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.logger = logging.getLogger(__name__)

    async def forward_request(
        self,
        server_url: str,
        api_key: str,
        request_data: Dict[str, Any],
        endpoint: str = "/v1/chat/completions"
    ) -> Dict[str, Any]:
        """转发请求到指定的服务器"""
        url = f"{server_url.rstrip('/')}{endpoint}"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

        try:
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.post(url, json=request_data, headers=headers) as response:
                    response_data = await response.json()
                    return {
                        "success": True,
                        "status": response.status,
                        "data": response_data
                    }
        except asyncio.TimeoutError:
            self.logger.error(f"请求超时: {url}")
            return {
                "success": False,
                "error": "请求超时"
            }
        except Exception as e:
            self.logger.error(f"请求失败: {url}, 错误: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def health_check(self, server_url: str) -> bool:
        """健康检查"""
        try:
            url = f"{server_url.rstrip('/')}/health"
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5)) as session:
                async with session.get(url) as response:
                    return response.status == 200
        except:
            return False

    async def get_model_list(self, server_url: str, api_key: str) -> Dict[str, Any]:
        """获取模型列表"""
        url = f"{server_url.rstrip('/')}/v1/models"
        headers = {
            "Authorization": f"Bearer {api_key}"
        }

        try:
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        return {
                            "success": True,
                            "data": data
                        }
                    else:
                        return {
                            "success": False,
                            "error": f"HTTP {response.status}"
                        }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
