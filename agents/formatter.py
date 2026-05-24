"""格式化 Agent"""

import json
from pathlib import Path
from typing import Any, Dict

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

from .base_agent import BaseAgent


class FormatterAgent(BaseAgent):
    """格式化 Agent

    职责：将生成的文档内容转换为规范的Word文档格式，
    应用专业模板和样式。
    """

    def __init__(self, api_key: str = "", model: str = "claude-sonnet-4-20250514"):
        super().__init__(
            name="格式化Agent",
            description="将内容转换为规范的Word文档",
            system_prompt="""你是一个文档格式化专家。
将项目管理文档内容转换为规范的Word格式，包括：
- 中文排版规范
- 标题层次分明
- 表格规范统一
- 段落格式标准""",
            api_key=api_key,
            model=model
        )
        self.doc = None

    def _init_document(self):
        """初始化Word文档"""
        self.doc = Document()

        # 全局字体设置
        style = self.doc.styles['Normal']
        style.font.name = '宋体'
        style.font.size = Pt(12)
        style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        style.paragraph_format.line_spacing = 1.5

    def _add_heading(self, text: str, level: int = 1):
        """添加标题"""
        h = self.doc.add_heading(text, level=level)
        for run in h.runs:
            run.font.name = '黑体'
            run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
            run.font.color.rgb = RGBColor(0, 0, 0)
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
        return h

    def _add_paragraph(self, text: str, bold: bool = False, align=None, indent: bool = False):
        """添加段落"""
        p = self.doc.add_paragraph()
        if indent:
            p.paragraph_format.first_line_indent = Pt(24)
        run = p.add_run(text)
        run.font.name = '宋体'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        run.font.size = Pt(12)
        run.bold = bold
        if align:
            p.alignment = align
        return p

    def _set_cell_font(self, cell, text: str, bold: bool = False, size: int = 12):
        """设置单元格字体"""
        cell.text = ''
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.font.name = '宋体'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        run.font.size = Pt(size)
        run.bold = bold

    def _add_table(self, headers: list, rows: list):
        """添加表格"""
        table = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        table.style = 'Table Grid'
        table.alignment = WD_TABLE_ALIGNMENT.CENTER

        # 表头
        for i, h in enumerate(headers):
            self._set_cell_font(table.rows[0].cells[i], h, bold=True)
            # 设置表头背景色
            shading = table.rows[0].cells[i]._element
            shading_elm = shading.makeelement(qn('w:shd'), {
                qn('w:fill'): '4472C4',
                qn('w:val'): 'clear'
            })
            shading.get_or_add_tcPr().append(shading_elm)
            for p in table.rows[0].cells[i].paragraphs:
                for r in p.runs:
                    r.font.color.rgb = RGBColor(255, 255, 255)

        # 数据行
        for r_idx, row_data in enumerate(rows):
            for c_idx, val in enumerate(row_data):
                self._set_cell_font(table.rows[r_idx + 1].cells[c_idx], str(val))

        self.doc.add_paragraph()
        return table

    def _add_cover_page(self, project_name: str, info: dict):
        """添加封面"""
        for _ in range(5):
            self.doc.add_paragraph()

        # 标题
        title = self.doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run(project_name)
        run.font.name = '黑体'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        run.font.size = Pt(28)
        run.bold = True

        self.doc.add_paragraph()

        # 副标题
        subtitle = self.doc.add_paragraph()
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = subtitle.add_run('项 目 章 程')
        run.font.name = '黑体'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        run.font.size = Pt(22)
        run.bold = True

        for _ in range(6):
            self.doc.add_paragraph()

        # 项目信息
        info_lines = [
            ('项目负责人：', info.get('manager', '')),
            ('学　　号：', info.get('student_id', '')),
            ('班　　级：', info.get('class', '')),
            ('编制日期：', info.get('date', '2026年5月'))
        ]
        for label, value in info_lines:
            p = self.doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run1 = p.add_run(label)
            run1.font.name = '宋体'
            run1.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
            run1.font.size = Pt(14)
            run2 = p.add_run(value)
            run2.font.name = '宋体'
            run2.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
            run2.font.size = Pt(14)
            run2.bold = True

        self.doc.add_page_break()

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """格式化文档

        Args:
            input_data: 包含文档内容的字典

        Returns:
            格式化后的文档路径
        """
        self.log("开始格式化文档...")

        # 初始化文档
        self._init_document()

        # 提取信息
        project_name = input_data.get("project_name", "项目文档")
        content = input_data.get("content", "")
        manager_info = input_data.get("manager_info", {})

        # 添加封面
        self._add_cover_page(project_name, manager_info)

        # 解析内容并添加到文档
        await self._parse_and_add_content(content)

        # 保存文档
        output_dir = Path("./output")
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / f"{project_name}项目章程.docx"
        self.doc.save(str(output_path))

        self.add_to_history("user", f"格式化文档：{project_name}")
        self.add_to_history("assistant", f"生成文档：{output_path}")

        self.log(f"文档格式化完成：{output_path}", "success")

        return {
            "output_path": str(output_path),
            "project_name": project_name,
            "_metadata": {
                "agent": self.name,
                "formatted": True
            }
        }

    async def _parse_and_add_content(self, content: str):
        """解析内容并添加到文档"""
        # 简化处理：直接添加文本内容
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.startswith('# '):
                self._add_heading(line[2:], level=1)
            elif line.startswith('## '):
                self._add_heading(line[3:], level=2)
            elif line.startswith('### '):
                self._add_heading(line[4:], level=3)
            elif line.startswith('- ') or line.startswith('* '):
                self._add_paragraph(line[2:], indent=True)
            elif line.startswith('**') and line.endswith('**'):
                self._add_paragraph(line.strip('*'), bold=True)
            else:
                self._add_paragraph(line, indent=True)
