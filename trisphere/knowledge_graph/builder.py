"""
知识图谱构建器 — 管理三科知识点之间的关联网络
"""

from datetime import date
from typing import List, Dict, Optional, Tuple
import uuid

from ..core import KnowledgeNode, Discipline, Storage


class KnowledgeGraph:
    """知识图谱 — 构建可迭代的知识网络"""

    def __init__(self, storage: Storage = None):
        self.storage = storage or Storage()
        self.nodes: Dict[str, KnowledgeNode] = {}
        self._load_nodes()

    def _load_nodes(self):
        data = self.storage.load_json("knowledge_graph.json", [])
        for n in data:
            node = KnowledgeNode(**n)
            self.nodes[node.id] = node

    def _save_nodes(self):
        data = [n.__dict__ for n in self.nodes.values()]
        self.storage.save_json("knowledge_graph.json", data)

    def add_node(self, title: str, discipline: str,
                 description: str = "", phase: int = 1,
                 connections: List[str] = None) -> KnowledgeNode:
        node = KnowledgeNode(
            id=str(uuid.uuid4()),
            title=title,
            discipline=discipline,
            description=description,
            connections=connections or [],
            phase=phase,
        )
        self.nodes[node.id] = node
        self._save_nodes()
        return node

    def connect_nodes(self, node_id_1: str, node_id_2: str):
        """连接两个知识点"""
        if node_id_1 in self.nodes and node_id_2 in self.nodes:
            if node_id_2 not in self.nodes[node_id_1].connections:
                self.nodes[node_id_1].connections.append(node_id_2)
            if node_id_1 not in self.nodes[node_id_2].connections:
                self.nodes[node_id_2].connections.append(node_id_1)
            self._save_nodes()

    def update_mastery(self, node_id: str, level: float):
        """更新掌握度"""
        if node_id in self.nodes:
            self.nodes[node_id].mastery_level = max(0.0, min(1.0, level))
            self._save_nodes()

    def get_by_discipline(self, discipline: str) -> List[KnowledgeNode]:
        return [n for n in self.nodes.values() if n.discipline == discipline]

    def get_by_phase(self, phase: int) -> List[KnowledgeNode]:
        return [n for n in self.nodes.values() if n.phase == phase]

    def find_connections(self, node_id: str, max_depth: int = 2) -> Dict[str, List[str]]:
        """寻找某节点的关联路径"""
        from collections import deque

        visited = set()
        paths = {node_id: []}
        queue = deque([(node_id, 0)])

        while queue:
            current, depth = queue.popleft()
            if depth >= max_depth:
                continue
            if current not in self.nodes:
                continue
            for neighbor in self.nodes[current].connections:
                if neighbor not in visited:
                    visited.add(neighbor)
                    paths[neighbor] = paths[current] + [current]
                    queue.append((neighbor, depth + 1))

        return paths

    def get_cross_discipline_connections(self) -> List[Tuple[KnowledgeNode, KnowledgeNode]]:
        """获取跨学科连接"""
        cross = []
        for node in self.nodes.values():
            for conn_id in node.connections:
                if conn_id in self.nodes:
                    conn = self.nodes[conn_id]
                    if node.discipline != conn.discipline:
                        if (node, conn) not in cross and (conn, node) not in cross:
                            cross.append((node, conn))
        return cross

    def display_graph_stats(self):
        """显示图谱统计"""
        total = len(self.nodes)
        by_disc = {}
        for disc in Discipline.ALL:
            by_disc[disc] = len(self.get_by_discipline(disc))

        connections = sum(len(n.connections) for n in self.nodes.values()) // 2
        cross = len(self.get_cross_discipline_connections())

        print(f"\n📊 知识图谱统计")
        print(f"{'=' * 36}")
        print(f"  总知识点: {total}")
        for disc, count in by_disc.items():
            print(f"  {Discipline.LABELS.get(disc, disc)}: {count}")
        print(f"  关联数量: {connections}")
        print(f"  跨学科连接: {cross}")
        print(f"{'=' * 36}")

    def add_seed_nodes(self):
        """添加种子知识点"""
        seeds = [
            ("微积分", Discipline.MATH, "导数和积分的基础理论", 1),
            ("线性代数", Discipline.MATH, "向量、矩阵、线性变换", 1),
            ("概率论", Discipline.MATH, "随机性和不确定性", 1),
            ("经典力学", Discipline.NATURAL_SCIENCE, "牛顿力学三大定律", 1),
            ("电磁学", Discipline.NATURAL_SCIENCE, "电场、磁场和电磁波", 1),
            ("热力学", Discipline.NATURAL_SCIENCE, "温度、能量和熵", 1),
            ("Python编程", Discipline.COMPUTER_SCIENCE, "Python语言基础", 1),
            ("数据结构", Discipline.COMPUTER_SCIENCE, "组织和存储数据的方式", 1),
            ("算法", Discipline.COMPUTER_SCIENCE, "解决问题的步骤和方法", 1),
            ("微分方程", Discipline.MATH, "描述变化率的方程", 2),
            ("统计力学", Discipline.NATURAL_SCIENCE, "微观到宏观的统计规律", 2),
            ("机器学习", Discipline.COMPUTER_SCIENCE, "让计算机从数据中学习", 2),
            ("信息论", Discipline.MATH, "信息的量化与传输", 2),
            ("量子力学", Discipline.NATURAL_SCIENCE, "微观世界的规律", 2),
            ("深度学习", Discipline.COMPUTER_SCIENCE, "多层神经网络的机器学习方法", 3),
        ]

        for title, discipline, desc, phase in seeds:
            self.add_node(title, discipline, desc, phase)

        # 建立跨学科连接
        connections = [
            ("微积分", "经典力学"),
            ("微积分", "电磁学"),
            ("微分方程", "经典力学"),
            ("线性代数", "机器学习"),
            ("概率论", "统计力学"),
            ("概率论", "机器学习"),
            ("算法", "Python编程"),
            ("数据结构", "算法"),
            ("信息论", "统计力学"),
            ("信息论", "深度学习"),
            ("量子力学", "线性代数"),
            ("机器学习", "深度学习"),
        ]

        title_to_id = {n.title: n.id for n in self.nodes.values()}
        for t1, t2 in connections:
            if t1 in title_to_id and t2 in title_to_id:
                self.connect_nodes(title_to_id[t1], title_to_id[t2])

        print(f"✅ 已添加 {len(seeds)} 个知识节点，{len(connections)} 条跨学科连接")
