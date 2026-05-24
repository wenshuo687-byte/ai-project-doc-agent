"""
网络图计算工具
=============

实现双代号网络图的关键路径法(CPM)计算，
包括事件最早时间、最迟时间、工作时差等。
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
import networkx as nx


@dataclass
class Activity:
    """活动（工作）"""
    name: str
    start_node: int
    end_node: int
    duration: float
    is_dummy: bool = False  # 是否为虚活动

    def __repr__(self):
        if self.is_dummy:
            return f"虚活动({self.start_node}→{self.end_node})"
        return f"{self.name}({self.start_node}→{self.end_node}, {self.duration}天)"


@dataclass
class EventTime:
    """事件时间参数"""
    earliest: float = 0  # 最早时间 TE
    latest: float = float('inf')  # 最迟时间 TL

    @property
    def slack(self) -> float:
        """事件时差"""
        return self.latest - self.earliest


@dataclass
class ActivityTime:
    """工作时间参数"""
    earliest_start: float = 0   # 最早开始时间 ES
    earliest_finish: float = 0  # 最早完成时间 EF
    latest_start: float = 0     # 最迟开始时间 LS
    latest_finish: float = 0    # 最迟完成时间 LF
    total_float: float = 0      # 总时差 TF
    free_float: float = 0       # 自由时差 FF
    is_critical: bool = False   # 是否为关键工作


class NetworkDiagramCalculator:
    """双代号网络图计算器

    实现关键路径法(CPM)的核心计算：
    1. 正向计算：求各事件最早时间 TE
    2. 逆向计算：求各事件最迟时间 TL
    3. 计算工作时差：总时差 TF、自由时差 FF
    4. 确定关键路径
    """

    def __init__(self):
        self.activities: List[Activity] = []
        self.nodes: set = set()
        self.event_times: Dict[int, EventTime] = {}
        self.activity_times: Dict[str, ActivityTime] = {}
        self.critical_path: List[str] = []
        self.total_duration: float = 0

    def add_activity(self, name: str, start: int, end: int, duration: float, is_dummy: bool = False):
        """添加活动"""
        activity = Activity(name, start, end, duration, is_dummy)
        self.activities.append(activity)
        self.nodes.add(start)
        self.nodes.add(end)

    def add_activities_from_list(self, activities: List[Dict]):
        """从列表批量添加活动

        Args:
            activities: 活动列表，每个活动为字典格式
                {"name": "A", "start": 1, "end": 2, "duration": 3}
        """
        for act in activities:
            self.add_activity(
                name=act.get("name", ""),
                start=act.get("start", 0),
                end=act.get("end", 0),
                duration=act.get("duration", 0),
                is_dummy=act.get("is_dummy", False)
            )

    def calculate(self) -> Dict:
        """执行完整的CPM计算

        Returns:
            包含所有计算结果的字典
        """
        if not self.activities:
            return {"error": "没有活动数据"}

        # 1. 正向计算 - 事件最早时间
        self._forward_pass()

        # 2. 逆向计算 - 事件最迟时间
        self._backward_pass()

        # 3. 计算工作时间参数
        self._calculate_activity_times()

        # 4. 确定关键路径
        self._find_critical_path()

        return self.get_results()

    def _forward_pass(self):
        """正向计算：求各事件最早时间 TE"""
        # 初始化
        self.event_times = {node: EventTime() for node in self.nodes}

        # 按节点编号顺序计算
        sorted_nodes = sorted(self.nodes)

        for node in sorted_nodes:
            # 找到以该节点为终点的所有活动
            incoming = [a for a in self.activities if a.end_node == node]

            if not incoming:
                # 起始节点
                self.event_times[node].earliest = 0
            else:
                # TE = max(所有紧前事件TE + 活动持续时间)
                max_time = 0
                for act in incoming:
                    prev_te = self.event_times[act.start_node].earliest
                    max_time = max(max_time, prev_te + act.duration)
                self.event_times[node].earliest = max_time

    def _backward_pass(self):
        """逆向计算：求各事件最迟时间 TL"""
        # 总工期
        end_node = max(self.nodes)
        self.total_duration = self.event_times[end_node].earliest

        # 设置终点事件的最迟时间
        self.event_times[end_node].latest = self.total_duration

        # 按节点编号逆序计算
        sorted_nodes = sorted(self.nodes, reverse=True)

        for node in sorted_nodes:
            if node == end_node:
                continue

            # 找到以该节点为起点的所有活动
            outgoing = [a for a in self.activities if a.start_node == node]

            if not outgoing:
                # 没有后续活动（应该是终点）
                self.event_times[node].latest = self.event_times[node].earliest
            else:
                # TL = min(所有紧后事件TL - 活动持续时间)
                min_time = float('inf')
                for act in outgoing:
                    next_tl = self.event_times[act.end_node].latest
                    min_time = min(min_time, next_tl - act.duration)
                self.event_times[node].latest = min_time

    def _calculate_activity_times(self):
        """计算各工作的时间参数"""
        self.activity_times = {}

        for act in self.activities:
            if act.is_dummy:
                continue

            te_start = self.event_times[act.start_node].earliest
            tl_end = self.event_times[act.end_node].latest

            # 最早开始时间 ES = 紧前事件的TE
            es = te_start
            # 最早完成时间 EF = ES + D
            ef = es + act.duration
            # 最迟完成时间 LF = 紧后事件的TL
            lf = tl_end
            # 最迟开始时间 LS = LF - D
            ls = lf - act.duration
            # 总时差 TF = LS - ES = LF - EF
            tf = ls - es
            # 自由时差 FF = 紧后事件TE - EF
            # 找紧后活动
            next_te = self._get_min_successor_te(act.end_node)
            ff = next_te - ef if next_te is not None else tf

            self.activity_times[act.name] = ActivityTime(
                earliest_start=es,
                earliest_finish=ef,
                latest_start=ls,
                latest_finish=lf,
                total_float=tf,
                free_float=ff,
                is_critical=(tf == 0)
            )

    def _get_min_successor_te(self, node: int) -> Optional[float]:
        """获取节点后继活动的最小TE"""
        outgoing = [a for a in self.activities if a.start_node == node]
        if not outgoing:
            return None
        return min(self.event_times[a.end_node].earliest for a in outgoing)

    def _find_critical_path(self):
        """确定关键路径"""
        # 关键工作：总时差为0的工作
        critical_activities = [
            name for name, times in self.activity_times.items()
            if times.is_critical
        ]

        # 构建关键路径
        self.critical_path = self._trace_critical_path(critical_activities)

    def _trace_critical_path(self, critical_activities: List[str]) -> List[str]:
        """追踪关键路径"""
        # 构建关键活动的邻接关系
        critical_acts = [a for a in self.activities if a.name in critical_activities]

        if not critical_acts:
            return []

        # 按节点顺序排列
        sorted_acts = sorted(critical_acts, key=lambda a: a.start_node)

        path = []
        for act in sorted_acts:
            if not path:
                path.append(act.name)
            else:
                path.append(" → " + act.name)

        return path

    def get_results(self) -> Dict:
        """获取计算结果"""
        return {
            "total_duration": self.total_duration,
            "event_times": {
                node: {
                    "earliest": times.earliest,
                    "latest": times.latest,
                    "slack": times.slack
                }
                for node, times in self.event_times.items()
            },
            "activity_times": {
                name: {
                    "ES": times.earliest_start,
                    "EF": times.earliest_finish,
                    "LS": times.latest_start,
                    "LF": times.latest_finish,
                    "TF": times.total_float,
                    "FF": times.free_float,
                    "is_critical": times.is_critical
                }
                for name, times in self.activity_times.items()
            },
            "critical_path": self.critical_path,
            "critical_activities": [
                name for name, times in self.activity_times.items()
                if times.is_critical
            ]
        }

    def get_all_paths(self) -> List[Dict]:
        """获取所有路径及其持续时间"""
        # 使用networkx找所有路径
        G = nx.DiGraph()

        for act in self.activities:
            G.add_edge(act.start_node, act.end_node, weight=act.duration, name=act.name)

        start = min(self.nodes)
        end = max(self.nodes)

        paths = []
        for path in nx.all_simple_paths(G, start, end):
            duration = 0
            path_names = []
            for i in range(len(path) - 1):
                edge_data = G[path[i]][path[i + 1]]
                duration += edge_data['weight']
                path_names.append(edge_data['name'])

            paths.append({
                "nodes": path,
                "activities": path_names,
                "duration": duration,
                "path_str": " → ".join(path_names)
            })

        return paths

    def print_report(self):
        """打印计算报告"""
        results = self.calculate()

        print("\n" + "=" * 60)
        print("双代号网络图 CPM 计算报告")
        print("=" * 60)

        # 1. 活动列表
        print("\n一、活动列表")
        print("-" * 40)
        for act in self.activities:
            print(f"  {act}")

        # 2. 事件时间参数
        print("\n二、事件时间参数")
        print("-" * 40)
        print(f"{'节点':<8}{'最早TE':<12}{'最迟TL':<12}{'时差':<8}")
        print("-" * 40)
        for node in sorted(self.nodes):
            times = self.event_times[node]
            print(f"①{node:<6}{times.earliest:<12.1f}{times.latest:<12.1f}{times.slack:<8.1f}")

        # 3. 工作时间参数
        print("\n三、工作时间参数")
        print("-" * 60)
        print(f"{'工作':<8}{'ES':<8}{'EF':<8}{'LS':<8}{'LF':<8}{'TF':<8}{'FF':<8}{'关键':<6}")
        print("-" * 60)
        for name, times in self.activity_times.items():
            critical = "✓" if times.is_critical else ""
            print(f"{name:<8}{times.earliest_start:<8.1f}{times.earliest_finish:<8.1f}"
                  f"{times.latest_start:<8.1f}{times.latest_finish:<8.1f}"
                  f"{times.total_float:<8.1f}{times.free_float:<8.1f}{critical:<6}")

        # 4. 关键路径
        print("\n四、关键路径")
        print("-" * 40)
        print(f"  关键路径: {''.join(self.critical_path)}")
        print(f"  总工期: {self.total_duration} 天")

        # 5. 所有路径
        print("\n五、所有路径")
        print("-" * 40)
        paths = self.get_all_paths()
        for i, path in enumerate(paths, 1):
            print(f"  路径{i}: {path['path_str']} = {path['duration']}天")


# 示例用法
if __name__ == "__main__":
    # 创建计算器
    calc = NetworkDiagramCalculator()

    # 添加活动（基于作业222的数据）
    activities = [
        {"name": "A", "start": 1, "end": 2, "duration": 3},
        {"name": "B", "start": 2, "end": 3, "duration": 4},
        {"name": "C", "start": 2, "end": 4, "duration": 2},
        {"name": "虚1", "start": 4, "end": 3, "duration": 0, "is_dummy": True},
        {"name": "D", "start": 3, "end": 5, "duration": 5},
        {"name": "E", "start": 4, "end": 6, "duration": 3},
        {"name": "虚2", "start": 5, "end": 6, "duration": 0, "is_dummy": True},
        {"name": "F", "start": 6, "end": 7, "duration": 2},
    ]

    calc.add_activities_from_list(activities)

    # 打印报告
    calc.print_report()
