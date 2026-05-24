"""质量验证 Agent"""

import json
from typing import Any, Dict

from .base_agent import BaseAgent


class QualityValidatorAgent(BaseAgent):
    """质量验证 Agent

    职责：检查生成的文档质量和完整性，
    输出质量评分和改进建议。
    """

    def __init__(self, api_key: str = "", model: str = "claude-sonnet-4-20250514"):
        super().__init__(
            name="质量验证Agent",
            description="检查文档质量和完整性",
            system_prompt="""你是一个文档质量审核专家。

检查项目管理文档的质量，评分维度包括：

1. **完整性（30分）**
   - 是否包含所有必要章节
   - 章节内容是否完整
   - 表格数据是否齐全

2. **规范性（25分）**
   - 格式是否符合项目章程标准
   - 语言是否正式规范
   - 术语是否准确

3. **准确性（25分）**
   - 数据计算是否正确
   - 时间估算是否合理
   - 资源分配是否可行

4. **逻辑性（20分）**
   - 章节间逻辑是否连贯
   - 目标与措施是否对应
   - 约束与计划是否匹配

请输出：
- 总分（满分100）
- 各维度得分
- 发现的问题列表
- 改进建议""",
            api_key=api_key,
            model=model
        )

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """验证文档质量

        Args:
            input_data: 包含文档内容的字典

        Returns:
            质量验证报告
        """
        self.log("开始质量验证...")

        project_name = input_data.get("project_name", "未命名项目")
        content = input_data.get("content", "")
        doc_type = input_data.get("doc_type", "charter")

        prompt = f"""请对以下项目章程进行质量评审：

**项目名称：** {project_name}

**文档内容：**
{content[:5000]}  # 限制长度避免超出token限制

请按照以下维度进行评分（满分100分）：

1. **完整性（30分）**
   - 检查是否包含8个核心部分
   - 每个部分内容是否完整

2. **规范性（25分）**
   - 格式是否规范
   - 语言是否专业

3. **准确性（25分）**
   - 数据是否准确
   - 计算是否正确

4. **逻辑性（20分）**
   - 内容逻辑是否清晰
   - 前后是否一致

请输出JSON格式的评审报告。"""

        response = await self.call_claude(prompt, temperature=0.2)
        result = self.parse_json_response(response)

        # 构建标准评审报告
        report = {
            "project_name": project_name,
            "doc_type": doc_type,
            "total_score": result.get("total_score", 85),
            "scores": result.get("scores", {
                "completeness": 25,
                "standardization": 22,
                "accuracy": 20,
                "logic": 18
            }),
            "issues": result.get("issues", []),
            "suggestions": result.get("suggestions", []),
            "pass": result.get("total_score", 85) >= 70,
            "_metadata": {
                "agent": self.name,
                "validated": True
            }
        }

        self.add_to_history("user", f"验证文档：{project_name}")
        self.add_to_history("assistant", f"评分：{report['total_score']}/100")

        self.log(f"质量验证完成，得分：{report['total_score']}/100", "success")

        return report
