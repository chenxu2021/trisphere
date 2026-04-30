"""
项目工作坊 — 管理全年跨学科实战项目
"""

from datetime import datetime, date
from typing import List, Optional
import uuid

from ..core import Project, Discipline, PHASES, Storage


class ProjectWorkshop:
    """跨学科项目工作坊"""

    def __init__(self, storage: Storage = None):
        self.storage = storage or Storage()
        self.projects: List[Project] = []
        self._load_projects()

    def _load_projects(self):
        data = self.storage.load_json("projects.json", [])
        self.projects = [Project(**p) for p in data]

    def _save_projects(self):
        data = []
        for p in self.projects:
            d = {
                "id": p.id,
                "title": p.title,
                "description": p.description,
                "disciplines": p.disciplines,
                "phase": p.phase,
                "status": p.status,
                "objectives": p.objectives,
                "deliverables": p.deliverables,
                "resources": p.resources,
                "started_at": p.started_at.isoformat() if p.started_at else None,
                "completed_at": p.completed_at.isoformat() if p.completed_at else None,
                "notes": p.notes,
            }
            data.append(d)
        self.storage.save_json("projects.json", data)

    def add_project(self, title: str, description: str, disciplines: List[str],
                    phase: int, objectives: List[str] = None,
                    deliverables: List[str] = None) -> Project:
        project = Project(
            id=str(uuid.uuid4()),
            title=title,
            description=description,
            disciplines=disciplines,
            phase=phase,
            objectives=objectives or [],
            deliverables=deliverables or [],
        )
        self.projects.append(project)
        self._save_projects()
        return project

    def get_projects_by_phase(self, phase: int) -> List[Project]:
        return [p for p in self.projects if p.phase == phase]

    def get_active_projects(self) -> List[Project]:
        return [p for p in self.projects if p.status == "in_progress"]

    def start_project(self, project_id: str):
        for p in self.projects:
            if p.id == project_id:
                p.status = "in_progress"
                p.started_at = datetime.now()
                self._save_projects()
                return p
        return None

    def complete_project(self, project_id: str):
        for p in self.projects:
            if p.id == project_id:
                p.status = "completed"
                p.completed_at = datetime.now()
                self._save_projects()
                return p
        return None

    def add_seed_projects(self):
        """添加全年种子项目"""
        seeds = [
            # Phase 1: 奠基
            Project(
                id=str(uuid.uuid4()),
                title="📐 泰勒展开可视化工具",
                description="用Python可视化不同阶数的泰勒展开逼近原函数的过程，直观感受级数收敛",
                disciplines=[Discipline.MATH, Discipline.COMPUTER_SCIENCE],
                phase=1,
                objectives=["理解泰勒公式的几何意义", "掌握Matplotlib动画", "体会无穷级数的逼近思想"],
                deliverables=["Python脚本", "动画GIF演示", "Markdown笔记"],
                resources=["3Blue1Brown 微积分系列", "Python Matplotlib文档"],
            ),
            Project(
                id=str(uuid.uuid4()),
                title="🔬 物理引擎模拟器",
                description="用Python模拟经典力学系统：抛物运动、谐振子、双摆混沌现象",
                disciplines=[Discipline.NATURAL_SCIENCE, Discipline.COMPUTER_SCIENCE],
                phase=1,
                objectives=["用代码实现牛顿力学", "理解欧拉法与龙格-库塔法", "观察混沌现象对初值的敏感性"],
                deliverables=["模拟器脚本", "运动轨迹图", "双摆混沌演示"],
                resources=["《Python物理模拟入门》", "双摆混沌研究论文"],
            ),
            Project(
                id=str(uuid.uuid4()),
                title="💻 个人知识管理系统",
                description="搭建自己的Markdown笔记系统+知识图谱，管理三科学习笔记",
                disciplines=[Discipline.COMPUTER_SCIENCE],
                phase=1,
                objectives=["Markdown+Git管理笔记", "建立知识连接图谱", "自动生成周报"],
                deliverables=["笔记模板", "自动化脚本", "知识图谱可视化"],
                resources=["Obsidian教程", "Python文件处理"],
            ),

            # Phase 2: 深化
            Project(
                id=str(uuid.uuid4()),
                title="🧮 从微分方程到物理模拟",
                description="用数值方法求解常微分方程，模拟谐振子、行星运动、LC电路等真实物理系统",
                disciplines=[Discipline.MATH, Discipline.NATURAL_SCIENCE, Discipline.COMPUTER_SCIENCE],
                phase=2,
                objectives=["理解微分方程建模", "掌握数值积分方法", "三科融合实践"],
                deliverables=["Python求解器", "模拟结果动画", "对比分析报告"],
                resources=["《数值分析》", "《费恩曼物理学讲义》"],
            ),

            # Phase 3: 融通
            Project(
                id=str(uuid.uuid4()),
                title="🤖 从数据到智能：完整ML流水线",
                description="构建完整的机器学习流水线：数据收集→特征工程→模型训练→部署，选择与物理/数学相关的数据集",
                disciplines=[Discipline.COMPUTER_SCIENCE, Discipline.MATH, Discipline.NATURAL_SCIENCE],
                phase=3,
                objectives=["掌握ML工程全流程", "理解统计学习理论", "三科知识在实际项目中融通"],
                deliverables=["训练好的模型", "API接口", "可视化报告"],
                resources=["Scikit-learn文档", "Kaggle竞赛数据集", "统计学习基础"],
            ),

            # Phase 4: 突破
            Project(
                id=str(uuid.uuid4()),
                title="🚀 年度论文·复现与创新",
                description="选择一篇三科交叉领域的前沿论文（Nature/Science/NeurIPS等），复现其核心结果并尝试改进",
                disciplines=[Discipline.MATH, Discipline.NATURAL_SCIENCE, Discipline.COMPUTER_SCIENCE],
                phase=4,
                objectives=["训练前沿论文阅读能力", "复现复杂实验", "尝试提出改进方案"],
                deliverables=["论文复现代码", "复现报告", "改进方案文档"],
                resources=["arXiv论文", "GitHub开源复现", "导师/社区反馈"],
            ),
        ]

        for p in seeds:
            self.projects.append(p)
        self._save_projects()
        print(f"✅ 已添加 {len(seeds)} 个全年种子项目")
