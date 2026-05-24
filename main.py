"""
智能项目文档生成 Agent 系统
============================

基于多 Agent 协作的自动化项目文档生成系统，
可将项目需求一键转化为规范的项目章程、WBS、网络计划图等专业文档。

作者: wenshuo687-byte
邮箱: wenshuo687@gmail.com
"""

import os
import json
import asyncio
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from agents import (
    RequirementParserAgent,
    DocumentPlannerAgent,
    ContentGeneratorAgent,
    FormatterAgent,
    QualityValidatorAgent
)
from config import DEFAULT_CONFIG, AGENT_ROLES

console = Console()


@dataclass
class GenerationResult:
    """文档生成结果"""
    success: bool
    files: List[str] = field(default_factory=list)
    quality_score: float = 0.0
    errors: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ProjectDocAgent:
    """项目文档生成 Agent 系统

    采用规划-执行-验证三阶段流水线架构，
    通过多个专业化 Agent 的协同工作，
    实现从项目需求到完整项目文档的自动化生成。

    核心特性：
    1. 多 Agent 协作：5个专业化 Agent 各司其职
    2. 长链推理：需求理解 → 文档规划 → 内容生成 → 格式化 → 质量验证
    3. 专业工具集成：WBS分解、关键路径计算、Word文档生成
    4. 模板复用：内置多种项目管理文档模板
    """

    def __init__(self, api_key: str = ""):
        """初始化 Agent 系统

        Args:
            api_key: Anthropic API Key，如果不提供则从环境变量读取
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
        self.model = DEFAULT_CONFIG.model

        # 初始化各个 Agent
        self.requirement_parser = RequirementParserAgent(
            api_key=self.api_key,
            model=self.model
        )
        self.document_planner = DocumentPlannerAgent(
            api_key=self.api_key,
            model=self.model
        )
        self.content_generator = ContentGeneratorAgent(
            api_key=self.api_key,
            model=self.model
        )
        self.formatter = FormatterAgent(
            api_key=self.api_key,
            model=self.model
        )
        self.quality_validator = QualityValidatorAgent(
            api_key=self.api_key,
            model=self.model
        )

        console.print(Panel(
            "[bold green]智能项目文档生成 Agent 系统已初始化[/bold green]\n"
            f"模型: {self.model}\n"
            f"Agent 数量: 5",
            title="系统状态",
            border_style="green"
        ))

    async def generate(self, user_input: str, doc_types: List[str] = None,
                       manager_info: Dict[str, str] = None) -> GenerationResult:
        """生成项目文档

        Args:
            user_input: 用户的项目需求描述
            doc_types: 需要生成的文档类型列表，默认为 ["charter"]
            manager_info: 项目负责人信息

        Returns:
            生成结果，包含文件路径和质量评分
        """
        if doc_types is None:
            doc_types = ["charter"]

        if manager_info is None:
            manager_info = {}

        console.print("\n" + "=" * 60)
        console.print("[bold cyan]开始生成项目文档[/bold cyan]")
        console.print("=" * 60 + "\n")

        result = GenerationResult(success=False)

        try:
            # 阶段 1: 需求解析
            console.print("[bold blue]阶段 1/5: 需求解析[/bold blue]")
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("正在解析项目需求...", total=None)
                requirements = await self.requirement_parser.process({
                    "user_input": user_input
                })
                progress.update(task, completed=True)

            console.print(f"  ✓ 项目名称: {requirements.get('project_name', '未知')}")

            # 阶段 2: 文档规划
            console.print("\n[bold blue]阶段 2/5: 文档规划[/bold blue]")
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("正在规划文档结构...", total=None)
                plan = await self.document_planner.process(requirements)
                progress.update(task, completed=True)

            console.print(f"  ✓ 规划了 {len(plan.get('documents', []))} 份文档")

            # 阶段 3: 内容生成
            console.print("\n[bold blue]阶段 3/5: 内容生成[/bold blue]")
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("正在生成文档内容...", total=None)
                content = await self.content_generator.process({
                    "project_name": requirements.get("project_name", "项目"),
                    "requirements": requirements,
                    "plan": plan,
                    "doc_type": doc_types[0] if doc_types else "charter"
                })
                progress.update(task, completed=True)

            console.print(f"  ✓ 生成了 {content.get('_metadata', {}).get('word_count', 0)} 字内容")

            # 阶段 4: 格式化
            console.print("\n[bold blue]阶段 4/5: 文档格式化[/bold blue]")
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("正在格式化文档...", total=None)
                formatted = await self.formatter.process({
                    "project_name": requirements.get("project_name", "项目"),
                    "content": content.get("content", ""),
                    "manager_info": manager_info
                })
                progress.update(task, completed=True)

            result.files.append(formatted.get("output_path", ""))
            console.print(f"  ✓ 文档已保存: {formatted.get('output_path', '')}")

            # 阶段 5: 质量验证
            console.print("\n[bold blue]阶段 5/5: 质量验证[/bold blue]")
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("正在验证文档质量...", total=None)
                validation = await self.quality_validator.process({
                    "project_name": requirements.get("project_name", "项目"),
                    "content": content.get("content", ""),
                    "doc_type": doc_types[0] if doc_types else "charter"
                })
                progress.update(task, completed=True)

            result.quality_score = validation.get("total_score", 0)
            console.print(f"  ✓ 质量评分: {result.quality_score}/100")

            # 显示验证详情
            if validation.get("issues"):
                console.print("\n[yellow]发现的问题:[/yellow]")
                for issue in validation["issues"][:3]:
                    console.print(f"  - {issue}")

            if validation.get("suggestions"):
                console.print("\n[green]改进建议:[/green]")
                for suggestion in validation["suggestions"][:3]:
                    console.print(f"  - {suggestion}")

            # 完成
            result.success = True
            result.metadata = {
                "project_name": requirements.get("project_name", "项目"),
                "doc_types": doc_types,
                "quality_score": result.quality_score
            }

            console.print("\n" + "=" * 60)
            console.print("[bold green]文档生成完成！[/bold green]")
            console.print("=" * 60)

            # 显示结果摘要
            self._print_summary(result)

        except Exception as e:
            result.errors.append(str(e))
            console.print(f"\n[bold red]生成失败: {str(e)}[/bold red]")

        return result

    def _print_summary(self, result: GenerationResult):
        """打印结果摘要"""
        summary = f"""
[bold]生成结果摘要[/bold]

  项目名称: {result.metadata.get('project_name', '未知')}
  文档类型: {', '.join(result.metadata.get('doc_types', []))}
  质量评分: {result.quality_score}/100
  生成文件: {len(result.files)} 个

  输出路径:
"""
        for f in result.files:
            summary += f"    - {f}\n"

        console.print(Panel(summary, title="完成", border_style="green"))

    async def batch_generate(self, projects: List[Dict[str, Any]]) -> List[GenerationResult]:
        """批量生成项目文档

        Args:
            projects: 项目列表，每个项目包含 user_input 和其他配置

        Returns:
            生成结果列表
        """
        results = []
        for i, project in enumerate(projects, 1):
            console.print(f"\n[bold cyan]处理项目 {i}/{len(projects)}[/bold cyan]")
            result = await self.generate(
                user_input=project.get("user_input", ""),
                doc_types=project.get("doc_types", ["charter"]),
                manager_info=project.get("manager_info", {})
            )
            results.append(result)
        return results


def main():
    """主函数 - 示例用法"""

    # 示例项目需求
    sample_requirement = """
    基于单片机的教室智能照明控制系统项目：

    项目背景：
    某高校10间公共教室（每间约80㎡，12盏18W LED灯）的传统照明系统存在以下问题：
    1. 人工开关控制，忘记关灯导致每日无效照明3-4小时
    2. 亮度固定，无法根据自然光调节，影响视力
    3. 缺乏故障监测，维修排查耗时

    项目目标：
    - 实现自动开关（有人开灯、无人关灯）
    - 实现亮度自动调节（根据自然光）
    - 实现故障自动报警
    - 预计降低能耗30%以上

    项目范围：10间教室
    项目周期：30天
    项目预算：5000元
    团队成员：王健豪（学号202302023056，自动化23-2班）
    """

    manager_info = {
        "manager": "王健豪",
        "student_id": "202302023056",
        "class": "自动化23-2",
        "date": "2026年5月"
    }

    # 初始化 Agent 系统
    agent = ProjectDocAgent()

    # 运行生成
    result = asyncio.run(agent.generate(
        user_input=sample_requirement,
        doc_types=["charter"],
        manager_info=manager_info
    ))

    if result.success:
        console.print("\n[bold green]成功！请查看生成的文档。[/bold green]")
    else:
        console.print("\n[bold red]失败！请检查错误信息。[/bold red]")


if __name__ == "__main__":
    main()
