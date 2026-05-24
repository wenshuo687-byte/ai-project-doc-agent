"""
资源估算工具
===========

实现项目资源需求的估算和计算。
"""

from typing import Dict, List
from dataclasses import dataclass, field


@dataclass
class ResourceItem:
    """资源项"""
    name: str
    category: str  # 类别：硬件、材料、人工、其他
    specification: str = ""  # 规格型号
    quantity: int = 1
    unit_price: float = 0
    unit: str = "个"

    @property
    def total_price(self) -> float:
        """总价"""
        return self.quantity * self.unit_price

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "category": self.category,
            "specification": self.specification,
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "total_price": self.total_price,
            "unit": self.unit
        }


class ResourceEstimator:
    """资源估算器

    功能：
    1. 资源需求清单生成
    2. 成本预算计算
    3. 资源分配优化
    """

    def __init__(self):
        self.resources: List[ResourceItem] = []
        self.categories: Dict[str, List[ResourceItem]] = {}

    def add_resource(self, name: str, category: str, specification: str = "",
                     quantity: int = 1, unit_price: float = 0, unit: str = "个"):
        """添加资源项"""
        resource = ResourceItem(
            name=name,
            category=category,
            specification=specification,
            quantity=quantity,
            unit_price=unit_price,
            unit=unit
        )
        self.resources.append(resource)

        # 按类别分组
        if category not in self.categories:
            self.categories[category] = []
        self.categories[category].append(resource)

    def add_hardware_resources(self, hardware_list: List[Dict]):
        """批量添加硬件资源"""
        for item in hardware_list:
            self.add_resource(
                name=item.get("name", ""),
                category="硬件设备",
                specification=item.get("spec", ""),
                quantity=item.get("quantity", 1),
                unit_price=item.get("price", 0),
                unit=item.get("unit", "个")
            )

    def add_material_resources(self, material_list: List[Dict]):
        """批量添加材料资源"""
        for item in material_list:
            self.add_resource(
                name=item.get("name", ""),
                category="辅助材料",
                specification=item.get("spec", ""),
                quantity=item.get("quantity", 1),
                unit_price=item.get("price", 0),
                unit=item.get("unit", "米")
            )

    def add_other_resources(self, other_list: List[Dict]):
        """批量添加其他资源"""
        for item in other_list:
            self.add_resource(
                name=item.get("name", ""),
                category="其他",
                specification=item.get("spec", ""),
                quantity=item.get("quantity", 1),
                unit_price=item.get("price", 0),
                unit=item.get("unit", "项")
            )

    def calculate_total_cost(self) -> float:
        """计算总成本"""
        return sum(r.total_price for r in self.resources)

    def calculate_category_costs(self) -> Dict[str, float]:
        """计算各类别成本"""
        return {
            category: sum(r.total_price for r in items)
            for category, items in self.categories.items()
        }

    def get_resource_table(self) -> List[Dict]:
        """获取资源表格数据"""
        table_data = []
        for i, resource in enumerate(self.resources, 1):
            table_data.append({
                "序号": i,
                "名称": resource.name,
                "类别": resource.category,
                "规格型号": resource.specification,
                "数量": resource.quantity,
                "单位": resource.unit,
                "单价(元)": resource.unit_price,
                "合计(元)": resource.total_price
            })
        return table_data

    def get_budget_summary(self) -> Dict:
        """获取预算摘要"""
        category_costs = self.calculate_category_costs()
        total_cost = self.calculate_total_cost()

        return {
            "total_cost": total_cost,
            "category_costs": category_costs,
            "item_count": len(self.resources),
            "categories": list(self.categories.keys())
        }

    def print_resource_list(self):
        """打印资源清单"""
        print("\n" + "=" * 80)
        print("资源需求清单")
        print("=" * 80)

        for category, items in self.categories.items():
            print(f"\n【{category}】")
            print("-" * 80)
            print(f"{'序号':<6}{'名称':<20}{'规格型号':<20}{'数量':<8}{'单价':<10}{'合计':<10}")
            print("-" * 80)

            category_total = 0
            for i, item in enumerate(items, 1):
                print(f"{i:<6}{item.name:<20}{item.specification:<20}"
                      f"{item.quantity:<8}{item.unit_price:<10.0f}{item.total_price:<10.0f}")
                category_total += item.total_price

            print("-" * 80)
            print(f"{'':>46}小计: {category_total:.0f}元")

        print("\n" + "=" * 80)
        print(f"总计: {self.calculate_total_cost():.0f}元")
        print("=" * 80)

    def print_budget_summary(self):
        """打印预算摘要"""
        summary = self.get_budget_summary()

        print("\n" + "=" * 60)
        print("项目预算摘要")
        print("=" * 60)

        print(f"\n资源总数: {summary['item_count']} 项")
        print(f"预算总额: {summary['total_cost']:.0f} 元")

        print("\n各类别预算:")
        print("-" * 40)
        for category, cost in summary['category_costs'].items():
            percentage = (cost / summary['total_cost'] * 100) if summary['total_cost'] > 0 else 0
            print(f"  {category}: {cost:.0f}元 ({percentage:.1f}%)")


# 示例用法
if __name__ == "__main__":
    # 创建资源估算器
    estimator = ResourceEstimator()

    # 添加硬件资源
    hardware = [
        {"name": "51单片机开发板", "spec": "STC89C52", "quantity": 10, "price": 45, "unit": "套"},
        {"name": "光敏传感器模块", "spec": "光敏电阻模块", "quantity": 10, "price": 8, "unit": "个"},
        {"name": "人体红外传感器", "spec": "HC-SR501", "quantity": 10, "price": 12, "unit": "个"},
        {"name": "LED驱动模块", "spec": "PWM调光模块", "quantity": 10, "price": 25, "unit": "套"},
        {"name": "蜂鸣器报警模块", "spec": "有源蜂鸣器", "quantity": 10, "price": 5, "unit": "个"},
        {"name": "继电器模块", "spec": "5V 4路继电器", "quantity": 10, "price": 15, "unit": "块"},
        {"name": "电源模块", "spec": "5V/12V电源", "quantity": 10, "price": 20, "unit": "套"},
        {"name": "PCB电路板", "spec": "定制", "quantity": 10, "price": 30, "unit": "块"},
    ]
    estimator.add_hardware_resources(hardware)

    # 添加材料资源
    materials = [
        {"name": "电线电缆", "spec": "RVV 2*0.5", "quantity": 500, "price": 1.6, "unit": "米"},
        {"name": "线槽及管材", "spec": "PVC", "quantity": 200, "price": 3, "unit": "米"},
        {"name": "绝缘胶带", "spec": "—", "quantity": 20, "price": 5, "unit": "卷"},
        {"name": "螺丝螺栓", "spec": "—", "quantity": 100, "price": 2, "unit": "套"},
    ]
    estimator.add_material_resources(materials)

    # 添加其他资源
    others = [
        {"name": "交通费用", "spec": "—", "quantity": 1, "price": 200, "unit": "次"},
        {"name": "预留机动", "spec": "—", "quantity": 1, "price": 500, "unit": "项"},
    ]
    estimator.add_other_resources(others)

    # 打印资源清单
    estimator.print_resource_list()
    estimator.print_budget_summary()
