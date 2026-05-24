# 🤖 智能项目文档生成 Agent 系统

> 基于多 Agent 协作的自动化项目文档生成系统，可将项目需求一键转化为规范的项目章程、WBS、网络计划图等专业文档。

## 📋 项目概述

本系统是一个基于 Claude API 构建的多 Agent 协作系统，专门用于自动生成项目管理相关文档。系统采用**规划-执行-验证**三阶段流水线架构，通过多个专业化 Agent 的协同工作，实现从项目需求到完整项目文档的自动化生成。

### 解决的核心痛点

1. **文档编写耗时**：传统项目章程、WBS等文档编写需要数小时，本系统可在5分钟内完成
2. **格式规范不一**：不同人员编写的文档格式差异大，系统输出统一规范化格式
3. **专业知识门槛**：项目管理文档需要专业知识，Agent 自动应用 PMBOK 等标准
4. **重复劳动**：相似项目文档需反复编写，系统支持模板复用和批量生成

### 核心逻辑流

```
用户输入项目需求
       ↓
┌─────────────────────────────────────────────────────────┐
│  Agent 1: 需求解析 Agent (Requirement Parser)           │
│  - 提取项目名称、背景、目标、约束等关键信息               │
│  - 结构化输出 JSON 格式的项目需求                         │
└─────────────────────────────────────────────────────────┘
       ↓
┌─────────────────────────────────────────────────────────┐
│  Agent 2: 文档规划 Agent (Document Planner)             │
│  - 根据需求规划文档结构                                   │
│  - 确定需要生成的文档类型和章节                           │
│  - 生成文档大纲                                          │
└─────────────────────────────────────────────────────────┘
       ↓
┌─────────────────────────────────────────────────────────┐
│  Agent 3: 内容生成 Agent (Content Generator)            │
│  - 按章节生成具体内容                                     │
│  - 调用专业工具：WBS分解、网络图计算、资源估算            │
│  - 长链推理确保逻辑一致性                                 │
└─────────────────────────────────────────────────────────┘
       ↓
┌─────────────────────────────────────────────────────────┐
│  Agent 4: 格式化 Agent (Formatter)                      │
│  - 将内容转换为 Word/PDF 格式                            │
│  - 应用专业模板和样式                                     │
│  - 生成表格、图表                                        │
└─────────────────────────────────────────────────────────┘
       ↓
┌─────────────────────────────────────────────────────────┐
│  Agent 5: 质量验证 Agent (Quality Validator)            │
│  - 检查文档完整性和规范性                                 │
│  - 验证计算结果正确性                                     │
│  - 输出质量评分和改进建议                                 │
└─────────────────────────────────────────────────────────┘
       ↓
输出完整项目文档
```

## 🏗️ 系统架构

```
ai-project-doc-agent/
├── main.py                    # 主程序入口
├── agents/                    # Agent 模块
│   ├── __init__.py
│   ├── base_agent.py         # Agent 基类
│   ├── requirement_parser.py # 需求解析 Agent
│   ├── document_planner.py   # 文档规划 Agent
│   ├── content_generator.py  # 内容生成 Agent
│   ├── formatter.py          # 格式化 Agent
│   └── quality_validator.py  # 质量验证 Agent
├── tools/                     # 工具模块
│   ├── __init__.py
│   ├── wbs_calculator.py     # WBS 分解工具
│   ├── network_diagram.py    # 网络图计算工具
│   ├── resource_estimator.py # 资源估算工具
│   └── docx_generator.py     # Word 文档生成工具
├── templates/                 # 文档模板
│   ├── project_charter.docx  # 项目章程模板
│   └── wbs_template.docx     # WBS模板
├── examples/                  # 示例输出
│   ├── smart_lighting/       # 智能照明系统项目
│   └── network_analysis/     # 网络计划分析
├── config.py                  # 配置文件
├── requirements.txt           # 依赖列表
└── README.md                  # 项目说明
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

### 3. 运行示例

```python
from main import ProjectDocAgent

# 初始化 Agent 系统
agent = ProjectDocAgent()

# 输入项目需求
requirement = """
基于单片机的教室智能照明控制系统项目：
- 覆盖10间教室，每间80㎡，12盏18W LED灯
- 实现自动开关、亮度调节、故障报警功能
- 项目周期30天，预算5000元
- 团队成员：王健豪（自动化23-2班）
"""

# 生成项目文档
output = agent.generate(requirement, doc_types=["charter", "wbs", "network_plan"])
print(f"文档已生成：{output.files}")
```

## 📊 核心特性

### 1. 多 Agent 协作
- 5个专业化 Agent 各司其职
- Agent 间通过结构化消息通信
- 支持并行处理提升效率

### 2. 长链推理
- 需求理解 → 文档规划 → 内容生成 → 格式化 → 质量验证
- 每个环节的输出作为下一环节的输入
- 支持反馈循环优化

### 3. 专业工具集成
- WBS 自动分解
- 关键路径法(CPM)计算
- 资源需求估算
- Word/PDF 文档生成

### 4. 模板复用
- 内置多种项目管理文档模板
- 支持自定义模板
- 跨项目经验复用

## 📈 使用统计

| 指标 | 传统方式 | Agent 方式 | 提升 |
|------|---------|-----------|------|
| 项目章程编写 | 2-3小时 | 5分钟 | 95% |
| WBS分解 | 1-2小时 | 3分钟 | 90% |
| 网络图绘制 | 1小时 | 2分钟 | 95% |
| 文档规范性 | 因人而异 | 统一标准 | - |

## 🔧 技术栈

- **LLM**: Claude 3.5 Sonnet / Claude 3 Opus
- **框架**: Anthropic Python SDK
- **文档生成**: python-docx
- **图表**: matplotlib, networkx
- **异步**: asyncio

## 📝 示例输出

### 项目章程示例
参见 `examples/smart_lighting/` 目录，包含完整的：
- 项目章程（8个核心部分）
- WBS 分解结构
- 双代号网络图
- 关键路径分析

### 生成的文档特点
- 符合 PMBOK 标准规范
- 中文排版，宋体/黑体字体
- 专业表格和图表
- 自动计算时间参数

## 🎯 应用场景

1. **高校课程作业**: 自动生成项目管理课程作业
2. **企业项目立项**: 快速生成项目章程和计划
3. **招投标文档**: 批量生成项目方案文档
4. **项目管理培训**: 作为教学辅助工具

## 📄 License

MIT License

## 👤 作者

- **wenshuo687-byte**
- Email: wenshuo687@gmail.com

## 🙏 致谢

- Anthropic 提供的 Claude API
- PMBOK 项目管理知识体系
- 开源社区的 python-docx、networkx 等库
