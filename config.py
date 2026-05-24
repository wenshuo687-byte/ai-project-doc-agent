"""项目配置文件"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class AgentConfig:
    """Agent 系统配置"""
    # Claude API 配置
    api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 4096
    temperature: float = 0.3

    # Agent 配置
    max_retries: int = 3
    timeout: int = 60

    # 文档输出配置
    output_dir: str = "./output"
    template_dir: str = "./templates"

    # 中文字体配置
    font_song: str = "宋体"
    font_hei: str = "黑体"
    font_size_body: int = 12
    font_size_title: int = 22


# 默认配置
DEFAULT_CONFIG = AgentConfig()


# Agent 角色定义
AGENT_ROLES = {
    "requirement_parser": {
        "name": "需求解析Agent",
        "description": "从用户输入中提取项目关键信息，输出结构化需求",
        "system_prompt": """你是一个专业的项目需求分析师。
你的任务是从用户的自然语言描述中提取项目的关键信息，包括：
- 项目名称
- 项目背景
- 项目目标
- 项目范围
- 约束条件（时间、成本、资源）
- 干系人信息

请以JSON格式输出结构化的项目需求。"""
    },
    "document_planner": {
        "name": "文档规划Agent",
        "description": "根据需求规划文档结构和章节",
        "system_prompt": """你是一个项目管理文档规划专家。
根据项目需求，规划需要生成的文档类型和结构：

1. 项目章程：包含8个核心部分
2. WBS：工作分解结构
3. 网络计划图：双代号网络图和关键路径

请输出文档大纲和章节结构。"""
    },
    "content_generator": {
        "name": "内容生成Agent",
        "description": "按章节生成具体文档内容",
        "system_prompt": """你是一个项目管理文档撰写专家。
根据文档大纲和项目需求，生成专业、规范的项目管理文档内容。

要求：
- 语言规范、逻辑清晰
- 符合PMBOK标准
- 数据准确、计算正确
- 中文表述，专业术语准确"""
    },
    "formatter": {
        "name": "格式化Agent",
        "description": "将内容转换为规范的Word文档",
        "system_prompt": """你是一个文档格式化专家。
将项目管理文档内容转换为规范的Word格式：

- 使用宋体/黑体字体
- 标题层次分明
- 表格规范统一
- 段落格式标准"""
    },
    "quality_validator": {
        "name": "质量验证Agent",
        "description": "检查文档质量和完整性",
        "system_prompt": """你是一个文档质量审核专家。
检查项目管理文档的质量，包括：

- 内容完整性
- 格式规范性
- 计算准确性
- 逻辑一致性

输出质量评分和改进建议。"""
    }
}


# 文档类型定义
DOC_TYPES = {
    "charter": {
        "name": "项目章程",
        "sections": [
            "项目名称",
            "项目背景与目标",
            "项目范围",
            "项目负责人及团队",
            "项目实施周期",
            "项目资源需求",
            "项目交付成果",
            "项目约束条件"
        ]
    },
    "wbs": {
        "name": "工作分解结构",
        "levels": 3  # WBS分解层级
    },
    "network_plan": {
        "name": "网络计划图",
        "methods": ["CPM", "PERT"]  # 关键路径法、计划评审技术
    }
}
