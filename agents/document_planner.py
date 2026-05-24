"""文档规划 Agent"""

import json
from typing import Any, Dict, List

from .base_agent import BaseAgent


class DocumentPlannerAgent(BaseAgent):
    """文档规划 Agent

    职责：根据解析后的项目需求，规划需要生成的文档类型和结构，
    输出文档大纲和章节安排。
    """

    def __init__(self, api_key: str = "", model: str = "claude-sonnet-4-20250514"):
        super().__init__(
            name="文档规划Agent",
            description="根据需求规划文档结构和章节",
            system_prompt="""你是一个项目管理文档规划专家。

根据项目需求，规划需要生成的文档类型和详细结构。

**支持的文档类型：**

1. **项目章程 (charter)**
   - 项目名称
   - 项目背景与目标
   - 项目范围
   - 项目负责人及团队
   - 项目实施周期
   - 项目资源需求
   - 项目交付成果
   - 项目约束条件

2. **WBS 工作分解结构 (wbs)**
   - 分解为3-4层级
   - 包含工作包描述
   - 估算工时和资源

3. **网络计划图 (network_plan)**
   - 活动列表
   - 前置依赖关系
   - 持续时间估算
   - 关键路径计算

请输出：
1. 需要生成的文档列表
2. 每份文档的详细章节大纲
3. 章节间的逻辑关系
4. 估算每部分的内容量（字数）""",
            api_key=api_key,
            model=model
        )

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """规划文档结构

        Args:
            input_data: 包含项目需求的字典

        Returns:
            文档规划结果
        """
        self.log("开始规划文档结构...")

        # 提取关键信息
        project_name = input_data.get("project_name", "未命名项目")
        requirements = json.dumps(input_data, ensure_ascii=False, indent=2)

        prompt = f"""请根据以下项目需求，规划需要生成的文档结构：

---项目需求---
{requirements}
---需求结束---

请输出详细的文档规划，包括：
1. 需要生成的文档类型（charter/wbs/network_plan）
2. 每份文档的章节结构
3. 章节内容要点
4. 表格和图表需求"""

        response = await self.call_claude(prompt, temperature=0.3)
        result = self.parse_json_response(response)

        # 构建标准化的规划结果
        plan = {
            "project_name": project_name,
            "documents": result.get("documents", [
                {
                    "type": "charter",
                    "name": "项目章程",
                    "sections": [
                        {"title": "项目名称", "content_type": "text"},
                        {"title": "项目背景与目标", "content_type": "text_with_list"},
                        {"title": "项目范围", "content_type": "text_with_list"},
                        {"title": "项目负责人及团队", "content_type": "table"},
                        {"title": "项目实施周期", "content_type": "table"},
                        {"title": "项目资源需求", "content_type": "table"},
                        {"title": "项目交付成果", "content_type": "list"},
                        {"title": "项目约束条件", "content_type": "list"}
                    ]
                }
            ]),
            "_metadata": {
                "agent": self.name,
                "planned": True
            }
        }

        self.add_to_history("user", f"规划项目：{project_name}")
        self.add_to_history("assistant", f"规划了 {len(plan['documents'])} 份文档")

        self.log(f"文档规划完成，共 {len(plan['documents'])} 份文档", "success")

        return plan
