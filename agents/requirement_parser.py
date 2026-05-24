"""需求解析 Agent"""

import json
from typing import Any, Dict

from .base_agent import BaseAgent


class RequirementParserAgent(BaseAgent):
    """需求解析 Agent

    职责：从用户输入的自然语言描述中提取项目关键信息，
    输出结构化的项目需求数据。
    """

    def __init__(self, api_key: str = "", model: str = "claude-sonnet-4-20250514"):
        super().__init__(
            name="需求解析Agent",
            description="从用户输入中提取项目关键信息，输出结构化需求",
            system_prompt="""你是一个专业的项目需求分析师。

你的任务是从用户的自然语言描述中提取项目的关键信息，包括：

1. **项目基本信息**
   - 项目名称
   - 项目背景（现存问题、痛点）
   - 项目目标（预期效果）

2. **项目范围**
   - 覆盖范围（如教室数量、面积等）
   - 工作内容
   - 不包含内容

3. **约束条件**
   - 时间约束（项目周期、阶段划分）
   - 成本约束（预算总额、分配）
   - 资源约束（人员、设备）
   - 质量约束（技术指标）
   - 安全约束

4. **干系人信息**
   - 项目负责人（姓名、学号、班级）
   - 团队成员

5. **交付成果**
   - 硬件交付物
   - 软件交付物
   - 文档交付物

请以JSON格式输出结构化的项目需求，确保信息完整、准确。
如果某些信息在输入中未明确提及，请根据上下文合理推断，并在输出中标注"推断"。""",
            api_key=api_key,
            model=model
        )

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理用户输入，提取项目需求

        Args:
            input_data: 包含用户输入的字典
                - user_input: 用户的自然语言描述

        Returns:
            结构化的项目需求数据
        """
        user_input = input_data.get("user_input", "")

        if not user_input:
            self.log("输入为空，无法解析", "error")
            return {"error": "输入为空"}

        self.log("开始解析项目需求...")

        # 构建提示词
        prompt = f"""请从以下项目描述中提取关键信息，输出JSON格式：

---项目描述开始---
{user_input}
---项目描述结束---

请输出完整的JSON结构，包含所有可提取的信息。"""

        # 调用 Claude API
        response = await self.call_claude(prompt, temperature=0.2)

        # 解析响应
        result = self.parse_json_response(response)

        # 添加元数据
        result["_metadata"] = {
            "agent": self.name,
            "input_length": len(user_input),
            "parsed": True
        }

        self.add_to_history("user", user_input[:200] + "...")
        self.add_to_history("assistant", json.dumps(result, ensure_ascii=False)[:200] + "...")

        self.log("需求解析完成", "success")

        return result


def create_requirement_parser(api_key: str = "") -> RequirementParserAgent:
    """创建需求解析 Agent 实例"""
    return RequirementParserAgent(api_key=api_key)
