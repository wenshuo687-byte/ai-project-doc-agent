"""Agent 基类"""

import json
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

import anthropic
from rich.console import Console

console = Console()


@dataclass
class AgentMessage:
    """Agent 消息"""
    role: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """Agent 基类"""

    def __init__(self, name: str, description: str, system_prompt: str,
                 api_key: str = "", model: str = "claude-sonnet-4-20250514"):
        self.name = name
        self.description = description
        self.system_prompt = system_prompt
        self.model = model

        # 初始化 Claude 客户端
        self.client = anthropic.Anthropic(api_key=api_key) if api_key else None

        # 消息历史
        self.message_history: List[AgentMessage] = []

    def log(self, message: str, level: str = "info"):
        """日志输出"""
        colors = {"info": "blue", "success": "green", "warning": "yellow", "error": "red"}
        color = colors.get(level, "white")
        console.print(f"[{color}][{self.name}][/{color}] {message}")

    async def call_claude(self, user_message: str, temperature: float = 0.3,
                          max_tokens: int = 4096) -> str:
        """调用 Claude API"""
        if not self.client:
            raise ValueError("Claude client not initialized. Please set ANTHROPIC_API_KEY.")

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=self.system_prompt,
                messages=[{"role": "user", "content": user_message}]
            )

            # 提取响应内容
            if response.content and len(response.content) > 0:
                return response.content[0].text
            return ""

        except Exception as e:
            self.log(f"Claude API 调用失败: {str(e)}", "error")
            raise

    def parse_json_response(self, response: str) -> Dict[str, Any]:
        """解析 JSON 响应"""
        try:
            # 尝试提取 JSON 块
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
            else:
                json_str = response.strip()

            return json.loads(json_str)
        except json.JSONDecodeError as e:
            self.log(f"JSON 解析失败: {str(e)}", "warning")
            return {"raw_response": response}

    def add_to_history(self, role: str, content: str, metadata: Dict[str, Any] = None):
        """添加消息到历史"""
        self.message_history.append(AgentMessage(
            role=role,
            content=content,
            metadata=metadata or {}
        ))

    @abstractmethod
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理输入数据，返回输出结果"""
        pass

    def get_history_summary(self) -> str:
        """获取历史摘要"""
        if not self.message_history:
            return "暂无历史记录"

        summary = f"=== {self.name} 消息历史 ===\n"
        for i, msg in enumerate(self.message_history[-5:], 1):  # 只显示最近5条
            summary += f"{i}. [{msg.role}] {msg.content[:100]}...\n"
        return summary
