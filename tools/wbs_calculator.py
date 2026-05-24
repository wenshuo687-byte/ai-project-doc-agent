"""
WBS 工作分解结构工具
===================

实现项目工作分解结构的自动生成和计算。
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class WorkPackage:
    """工作包"""
    id: str
    name: str
    description: str
    duration: float = 0  # 持续时间（天）
    cost: float = 0  # 成本（元）
    resources: List[str] = field(default_factory=list)  # 所需资源
    children: List['WorkPackage'] = field(default_factory=list)
    level: int = 0

    def add_child(self, child: 'WorkPackage'):
        """添加子工作包"""
        child.level = self.level + 1
        self.children.append(child)

    def total_duration(self) -> float:
        """计算总持续时间（包含子工作包）"""
        if not self.children:
            return self.duration
        return sum(child.total_duration() for child in self.children)

    def total_cost(self) -> float:
        """计算总成本（包含子工作包）"""
        if not self.children:
            return self.cost
        return sum(child.total_cost() for child in self.children)

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "duration": self.duration,
            "cost": self.cost,
            "resources": self.resources,
            "level": self.level,
            "total_duration": self.total_duration(),
            "total_cost": self.total_cost(),
            "children": [child.to_dict() for child in self.children]
        }


class WBSCalculator:
    """WBS 工作分解结构计算器

    功能：
    1. 自动生成WBS分解结构
    2. 计算各层级工作包的工期和成本
    3. 输出WBS字典和表格
    """

    def __init__(self):
        self.root: Optional[WorkPackage] = None
        self.all_packages: List[WorkPackage] = []

    def create_project_wbs(self, project_name: str, phases: List[Dict]) -> WorkPackage:
        """创建项目WBS

        Args:
            project_name: 项目名称
            phases: 项目阶段列表，每个阶段包含子任务

        Returns:
            根工作包
        """
        self.root = WorkPackage(
            id="0",
            name=project_name,
            description=f"{project_name}的完整工作范围",
            level=0
        )

        for i, phase in enumerate(phases, 1):
            phase_package = WorkPackage(
                id=f"{i}",
                name=phase.get("name", f"阶段{i}"),
                description=phase.get("description", ""),
                duration=phase.get("duration", 0),
                cost=phase.get("cost", 0),
                level=1
            )

            # 添加子任务
            for j, task in enumerate(phase.get("tasks", []), 1):
                task_package = WorkPackage(
                    id=f"{i}.{j}",
                    name=task.get("name", f"任务{j}"),
                    description=task.get("description", ""),
                    duration=task.get("duration", 0),
                    cost=task.get("cost", 0),
                    resources=task.get("resources", []),
                    level=2
                )

                # 添加子子任务（如果有）
                for k, subtask in enumerate(task.get("subtasks", []), 1):
                    subtask_package = WorkPackage(
                        id=f"{i}.{j}.{k}",
                        name=subtask.get("name", f"子任务{k}"),
                        description=subtask.get("description", ""),
                        duration=subtask.get("duration", 0),
                        cost=subtask.get("cost", 0),
                        resources=subtask.get("resources", []),
                        level=3
                    )
                    task_package.add_child(subtask_package)

                phase_package.add_child(task_package)

            self.root.add_child(phase_package)

        # 收集所有工作包
        self._collect_all_packages(self.root)

        return self.root

    def _collect_all_packages(self, package: WorkPackage):
        """递归收集所有工作包"""
        self.all_packages.append(package)
        for child in package.children:
            self._collect_all_packages(child)

    def get_wbs_dictionary(self) -> Dict:
        """获取WBS字典"""
        if not self.root:
            return {}
        return self.root.to_dict()

    def get_work_packages_table(self) -> List[Dict]:
        """获取工作包表格数据"""
        table_data = []
        for package in self.all_packages:
            if package.children:  # 只显示叶子节点
                continue
            table_data.append({
                "WBS编码": package.id,
                "工作名称": package.name,
                "描述": package.description,
                "持续时间(天)": package.duration,
                "成本(元)": package.cost,
                "资源": ", ".join(package.resources) if package.resources else "-"
            })
        return table_data

    def calculate_project_duration(self) -> float:
        """计算项目总工期（关键路径）"""
        if not self.root:
            return 0

        # 简化计算：取各阶段最大工期之和
        max_duration = 0
        for phase in self.root.children:
            phase_max = phase.total_duration()
            max_duration += phase_max

        return max_duration

    def calculate_project_cost(self) -> float:
        """计算项目总成本"""
        if not self.root:
            return 0
        return self.root.total_cost()

    def print_wbs(self, package: WorkPackage = None, indent: int = 0):
        """打印WBS结构"""
        if package is None:
            package = self.root

        if package is None:
            print("WBS为空")
            return

        prefix = "  " * indent
        print(f"{prefix}[{package.id}] {package.name}")
        if package.description:
            print(f"{prefix}    描述: {package.description}")
        if package.duration > 0:
            print(f"{prefix}    工期: {package.duration}天")
        if package.cost > 0:
            print(f"{prefix}    成本: {package.cost}元")

        for child in package.children:
            self.print_wbs(child, indent + 1)

    def print_summary(self):
        """打印WBS摘要"""
        if not self.root:
            print("WBS为空")
            return

        print("\n" + "=" * 60)
        print("WBS 工作分解结构摘要")
        print("=" * 60)

        print(f"\n项目名称: {self.root.name}")
        print(f"总工期: {self.calculate_project_duration()} 天")
        print(f"总成本: {self.calculate_project_cost()} 元")
        print(f"工作包数量: {len(self.all_packages)} 个")

        print("\n阶段分解:")
        print("-" * 40)
        for phase in self.root.children:
            print(f"  [{phase.id}] {phase.name}")
            print(f"      工期: {phase.total_duration()}天, 成本: {phase.total_cost()}元")
            for task in phase.children:
                print(f"    [{task.id}] {task.name}")
                if task.children:
                    for subtask in task.children:
                        print(f"      [{subtask.id}] {subtask.name}")


# 示例用法
if __name__ == "__main__":
    # 创建WBS计算器
    wbs = WBSCalculator()

    # 定义项目阶段
    phases = [
        {
            "name": "项目准备",
            "description": "需求调研与采购",
            "duration": 5,
            "tasks": [
                {"name": "需求调研", "duration": 2, "cost": 0},
                {"name": "设备采购", "duration": 3, "cost": 2110},
                {"name": "材料准备", "duration": 2, "cost": 1850}
            ]
        },
        {
            "name": "设计编程",
            "description": "方案设计与软件开发",
            "duration": 10,
            "tasks": [
                {"name": "方案设计", "duration": 3, "cost": 0},
                {"name": "电路设计", "duration": 3, "cost": 300},
                {"name": "程序编写", "duration": 4, "cost": 0}
            ]
        },
        {
            "name": "安装调试",
            "description": "现场安装与系统调试",
            "duration": 10,
            "tasks": [
                {"name": "传感器安装", "duration": 4, "cost": 0},
                {"name": "线路改造", "duration": 3, "cost": 0},
                {"name": "系统调试", "duration": 3, "cost": 0}
            ]
        },
        {
            "name": "试运行验收",
            "description": "系统试运行与项目验收",
            "duration": 5,
            "tasks": [
                {"name": "试运行", "duration": 3, "cost": 0},
                {"name": "问题整改", "duration": 1, "cost": 0},
                {"name": "项目验收", "duration": 1, "cost": 0}
            ]
        }
    ]

    # 创建WBS
    wbs.create_project_wbs("基于单片机的教室智能照明控制系统", phases)

    # 打印WBS
    wbs.print_wbs()
    wbs.print_summary()
