"""内容生成 Agent"""

import json
from typing import Any, Dict

from .base_agent import BaseAgent


class ContentGeneratorAgent(BaseAgent):
    """内容生成 Agent

    职责：根据文档规划和项目需求，生成具体的文档内容，
    包括文字描述、表格数据、计算结果等。
    """

    def __init__(self, api_key: str = "", model: str = "claude-sonnet-4-20250514"):
        super().__init__(
            name="内容生成Agent",
            description="按章节生成具体文档内容",
            system_prompt="""你是一个项目管理文档撰写专家。

根据文档大纲和项目需求，生成专业、规范的项目管理文档内容。

**撰写要求：**

1. **语言规范**
   - 使用正式的书面语
   - 专业术语准确（参照PMBOK标准）
   - 中文表述，无语法错误

2. **逻辑清晰**
   - 章节层次分明
   - 段落衔接自然
   - 论述有理有据

3. **数据准确**
   - 数字计算正确
   - 时间估算合理
   - 资源分配可行

4. **格式规范**
   - 标题使用黑体
   - 正文使用宋体
   - 表格统一格式

**输出要求：**
- 按章节输出内容
- 表格使用Markdown格式
- 标注需要特殊格式的部分""",
            api_key=api_key,
            model=model
        )

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """生成文档内容

        Args:
            input_data: 包含项目需求和文档规划的字典

        Returns:
            生成的文档内容
        """
        self.log("开始生成文档内容...")

        # 提取信息
        project_name = input_data.get("project_name", "未命名项目")
        requirements = input_data.get("requirements", {})
        plan = input_data.get("plan", {})
        doc_type = input_data.get("doc_type", "charter")

        prompt = f"""请根据以下信息生成项目章程内容：

**项目信息：**
{json.dumps(requirements, ensure_ascii=False, indent=2)}

**文档规划：**
{json.dumps(plan, ensure_ascii=False, indent=2)}

请生成完整的项目章程内容，包含以下8个部分：

1. **项目名称**：居中显示，使用黑体

2. **项目背景与目标**
   - 项目背景：描述现存问题（3个痛点）
   - 项目目标：列出4项具体目标

3. **项目范围**
   - 覆盖范围
   - 工作内容（4项）
   - 不包含内容（3项）

4. **项目负责人及团队**
   - 表格：姓名、学号、班级、职责

5. **项目实施周期**
   - 表格：阶段、时间、主要工作、交付成果
   - 4个阶段，总计30天

6. **项目资源需求**
   - 硬件设备表格
   - 辅助材料表格
   - 其他资源表格
   - 总预算汇总

7. **项目交付成果**
   - 硬件交付物
   - 软件交付物
   - 文档交付物
   - 功能交付物

8. **项目约束条件**
   - 时间约束
   - 技术约束
   - 预算约束
   - 质量约束
   - 安全约束

请用中文撰写，内容专业、完整、可操作。"""

        response = await self.call_claude(prompt, max_tokens=6000, temperature=0.3)

        # 构建内容结构
        content = {
            "project_name": project_name,
            "doc_type": doc_type,
            "content": response,
            "sections": self._extract_sections(response),
            "_metadata": {
                "agent": self.name,
                "generated": True,
                "word_count": len(response)
            }
        }

        self.add_to_history("user", f"生成{doc_type}内容")
        self.add_to_history("assistant", f"生成了 {len(response)} 字的内容")

        self.log(f"文档内容生成完成，共 {len(response)} 字", "success")

        return content

    def _extract_sections(self, content: str) -> list:
        """提取章节标题"""
        sections = []
        lines = content.split('\n')
        for line in lines:
            if line.strip().startswith('#') or line.strip().startswith('**') and line.strip().endswith('**'):
                sections.append(line.strip().strip('#').strip('*').strip())
        return sections
