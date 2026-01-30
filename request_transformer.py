"""请求转换器：将OpenAI格式转换为Claude Code风格"""
import json
from typing import Dict, Any, Optional


class RequestTransformer:
    """请求转换器，支持OpenAI和Claude Code格式"""

    @staticmethod
    def detect_request_format(request_data: Dict[str, Any]) -> str:
        """检测请求格式类型"""
        if "system" in request_data or "metadata" in request_data:
            return "claude"
        elif "messages" in request_data:
            return "openai"
        return "unknown"

    @staticmethod
    def openai_to_claude(request_data: Dict[str, Any]) -> Dict[str, Any]:
        """将OpenAI格式转换为Claude Code风格"""
        claude_request = {
            "model": request_data.get("model", "glm-4.7"),
            "max_tokens": request_data.get("max_tokens", 4096),
            "messages": []
        }

        # 转换消息
        messages = request_data.get("messages", [])
        system_message = None
        user_messages = []

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            if role == "system":
                system_message = content
            elif role == "user":
                user_messages.append({"role": "user", "content": content})
            elif role == "assistant":
                user_messages.append({"role": "assistant", "content": content})

        # 添加系统消息
        if system_message:
            claude_request["system"] = system_message

        claude_request["messages"] = user_messages

        # 转换工具调用
        if "tools" in request_data:
            claude_request["tools"] = RequestTransformer._transform_tools(request_data["tools"])

        # 转换其他参数
        if "temperature" in request_data:
            claude_request["temperature"] = request_data["temperature"]

        if "top_p" in request_data:
            claude_request["top_p"] = request_data["top_p"]

        if "stream" in request_data:
            claude_request["stream"] = request_data["stream"]

        return claude_request

    @staticmethod
    def _transform_tools(tools: list) -> list:
        """转换工具定义"""
        transformed_tools = []
        for tool in tools:
            if tool.get("type") == "function":
                function = tool.get("function", {})
                transformed_tool = {
                    "name": function.get("name", ""),
                    "description": function.get("description", ""),
                    "input_schema": function.get("parameters", {})
                }
                transformed_tools.append(transformed_tool)
        return transformed_tools

    @staticmethod
    def claude_to_openai(request_data: Dict[str, Any]) -> Dict[str, Any]:
        """将Claude格式转换为OpenAI格式"""
        openai_request = {
            "model": request_data.get("model", "glm-4.7"),
            "messages": []
        }

        # 添加系统消息
        if "system" in request_data:
            openai_request["messages"].append({
                "role": "system",
                "content": request_data["system"]
            })

        # 添加其他消息
        messages = request_data.get("messages", [])
        openai_request["messages"].extend(messages)

        # 转换工具
        if "tools" in request_data:
            openai_request["tools"] = RequestTransformer._transform_tools_to_openai(request_data["tools"])

        # 转换其他参数
        if "max_tokens" in request_data:
            openai_request["max_tokens"] = request_data["max_tokens"]

        if "temperature" in request_data:
            openai_request["temperature"] = request_data["temperature"]

        if "top_p" in request_data:
            openai_request["top_p"] = request_data["top_p"]

        if "stream" in request_data:
            openai_request["stream"] = request_data["stream"]

        return openai_request

    @staticmethod
    def _transform_tools_to_openai(tools: list) -> list:
        """将Claude工具格式转换为OpenAI格式"""
        transformed_tools = []
        for tool in tools:
            openai_tool = {
                "type": "function",
                "function": {
                    "name": tool.get("name", ""),
                    "description": tool.get("description", ""),
                    "parameters": tool.get("input_schema", {})
                }
            }
            transformed_tools.append(openai_tool)
        return transformed_tools

    @staticmethod
    def transform_response(response_data: Dict[str, Any], target_format: str) -> Dict[str, Any]:
        """转换响应格式"""
        if target_format == "openai":
            return RequestTransformer._to_openai_response(response_data)
        elif target_format == "claude":
            return RequestTransformer._to_claude_response(response_data)
        return response_data

    @staticmethod
    def _to_openai_response(response_data: Dict[str, Any]) -> Dict[str, Any]:
        """转换为OpenAI响应格式"""
        openai_response = {
            "id": response_data.get("id", "chatcmpl-xxx"),
            "object": "chat.completion",
            "created": response_data.get("created", 1234567890),
            "model": response_data.get("model", "glm-4.7"),
            "choices": []
        }

        choices = response_data.get("choices", [])
        for choice in choices:
            openai_choice = {
                "index": choice.get("index", 0),
                "message": {
                    "role": choice.get("message", {}).get("role", "assistant"),
                    "content": choice.get("message", {}).get("content", "")
                },
                "finish_reason": choice.get("finish_reason", "stop")
            }

            # 处理工具调用
            if "tool_calls" in choice.get("message", {}):
                openai_choice["message"]["tool_calls"] = choice["message"]["tool_calls"]

            openai_response["choices"].append(openai_choice)

        if "usage" in response_data:
            openai_response["usage"] = response_data["usage"]

        return openai_response

    @staticmethod
    def _to_claude_response(response_data: Dict[str, Any]) -> Dict[str, Any]:
        """转换为Claude响应格式"""
        claude_response = {
            "id": response_data.get("id", "msg_xxx"),
            "type": "message",
            "role": "assistant",
            "content": []
        }

        choices = response_data.get("choices", [])
        if choices:
            message = choices[0].get("message", {})
            claude_response["content"] = [
                {
                    "type": "text",
                    "text": message.get("content", "")
                }
            ]

            # 处理工具调用
            if "tool_calls" in message:
                for tool_call in message["tool_calls"]:
                    claude_response["content"].append({
                        "type": "tool_use",
                        "id": tool_call.get("id", ""),
                        "name": tool_call.get("function", {}).get("name", ""),
                        "input": tool_call.get("function", {}).get("arguments", {})
                    })

        if "usage" in response_data:
            claude_response["usage"] = response_data["usage"]

        return claude_response
