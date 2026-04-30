"""
学习路线构建器 — 根据全年规划生成每日任务
"""

from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any
import uuid
import json
import os

from ..core import StudyTask, DailyPlan, Discipline, PHASES, Storage
from ..curriculum.loader import CurriculumLoader, CurriculumEntry


class LearningPathBuilder:
    """学习路线构建器"""

    def __init__(self, storage: Storage = None):
        self.storage = storage or Storage()
        self.tasks = []

    def generate_week(self, week: int, start_date: date = None) -> List[DailyPlan]:
        """
        生成某周的每日计划
        week: 第几周 (1-52)
        """
        if start_date is None:
            start_date = date.today()

        # 计算该周开始的日期
        week_start = start_date + timedelta(weeks=week - 1)
        # 调整到周一
        week_start = week_start - timedelta(days=week_start.weekday())

        phase = self._get_phase(week)
        plans = []

        for day_offset in range(7):
            current_date = week_start + timedelta(days=day_offset)
            is_weekend = day_offset >= 5

            tasks = self._get_tasks_for_day(week, day_offset, phase, is_weekend)
            plan = DailyPlan(
                date=current_date,
                tasks=tasks,
            )
            plan.calculate_stats()
            plans.append(plan)

        return plans

    def _get_phase(self, week: int) -> int:
        """根据周数确定阶段"""
        if week <= 12:
            return 1
        elif week <= 24:
            return 2
        elif week <= 36:
            return 3
        else:
            return 4

    def _get_tasks_for_day(self, week: int, day_offset: int, phase: int, is_weekend: bool) -> List[StudyTask]:
        """生成某天的学习任务"""
        tasks = []

        if is_weekend:
            # 周末：复习 + 项目
            tasks.extend(self._weekend_tasks(week, phase))
        else:
            # 工作日：日间学习
            tasks.extend(self._weekday_tasks(week, phase))

        return tasks

    def _weekday_tasks(self, week: int, phase: int) -> List[StudyTask]:
        """工作日任务：三科轮转"""
        disciplines_order = [
            Discipline.MATH,
            Discipline.NATURAL_SCIENCE,
            Discipline.COMPUTER_SCIENCE,
        ]

        tasks = []
        # 上午：数学（2小时）
        tasks.append(self._create_task(
            discipline=Discipline.MATH,
            week=week,
            phase=phase,
            slot="morning",
        ))

        # 中午：自然科学（1.5小时）
        tasks.append(self._create_task(
            discipline=Discipline.NATURAL_SCIENCE,
            week=week,
            phase=phase,
            slot="afternoon",
        ))

        # 下午：计算机科学（1.5小时）
        tasks.append(self._create_task(
            discipline=Discipline.COMPUTER_SCIENCE,
            week=week,
            phase=phase,
            slot="evening",
        ))

        return tasks

    def _weekend_tasks(self, week: int, phase: int) -> List[StudyTask]:
        """周末任务：复习 + 综合项目"""
        tasks = []

        # 复习任务
        tasks.append(StudyTask(
            id=str(uuid.uuid4()),
            discipline=Discipline.MATH,
            title="📖 本周数学复习",
            description="回顾本周数学概念，整理笔记，做错题分析",
            duration_minutes=60,
            phase=phase,
            week=week,
            difficulty=2,
            tags=["复习"],
        ))

        tasks.append(StudyTask(
            id=str(uuid.uuid4()),
            discipline=Discipline.NATURAL_SCIENCE,
            title="📖 本周自然科学复习",
            description="整理本周物理/自然科学概念图，梳理知识体系",
            duration_minutes=60,
            phase=phase,
            week=week,
            difficulty=2,
            tags=["复习"],
        ))

        tasks.append(StudyTask(
            id=str(uuid.uuid4()),
            discipline=Discipline.COMPUTER_SCIENCE,
            title="💻 编程练习 + 项目时间",
            description="用代码实现本周学到的数学或物理概念",
            duration_minutes=90,
            phase=phase,
            week=week,
            difficulty=3,
            tags=["项目", "实践"],
        ))

        return tasks

    def _create_task(self, discipline: str, week: int, phase: int, slot: str) -> StudyTask:
        """创建单个学习任务"""
        topics = self._get_topic(discipline, week, phase)

        durations = {"morning": 120, "afternoon": 90, "evening": 90}
        emojis = {
            Discipline.MATH: "📐",
            Discipline.NATURAL_SCIENCE: "🔬",
            Discipline.COMPUTER_SCIENCE: "💻",
        }

        return StudyTask(
            id=str(uuid.uuid4()),
            discipline=discipline,
            title=f"{emojis.get(discipline, '📚')} {topics}",
            description=f"第{week}周 {discipline} 学习 · 阶段{phase}",
            duration_minutes=durations.get(slot, 90),
            phase=phase,
            week=week,
            tags=[discipline, f"phase_{phase}"],
        )

    def _get_topic(self, discipline: str, week: int, phase: int) -> str:
        """获取每周的学科主题"""
        topics = {
            Discipline.MATH: {
                1: [
                    "初等数学查漏补缺：代数基础",
                    "初等数学查漏补缺：几何基础",
                    "函数入门：一次函数与二次函数",
                    "函数进阶：指数与对数",
                    "三角函数直觉",
                    "导数直觉：变化率",
                    "积分直觉：累积",
                    "微积分基础",
                    "线性代数：向量空间",
                    "线性代数：矩阵与变换",
                    "概率直觉",
                    "阶段总结与项目实践",
                ],
                2: [
                    "多变量微积分（梯度）",
                    "多变量微积分（散度与旋度）",
                    "常微分方程（谐振子）",
                    "线性代数深化（特征值）",
                    "奇异值分解与应用",
                    "离散数学：图论基础",
                    "离散数学：组合数学",
                    "统计推断基础",
                    "概率分布深入",
                    "信息论入门",
                    "数值计算基础",
                    "阶段总结与跨学科项目",
                ],
                3: [
                    "复变函数入门",
                    "傅里叶变换直觉",
                    "优化理论入门",
                    "凸优化算法",
                    "随机过程初步",
                    "马尔可夫链",
                    "微分几何直觉",
                    "拓扑学初探",
                    "群论基础",
                    "泛函分析初步",
                    "数学在机器学习中的应用",
                    "阶段总结：三科融合项目",
                ],
                4: [
                    "领域论文阅读与复现",
                    "前沿数学工具探索",
                    "数学研究项目",
                    "综合项目冲刺",
                    "综合项目冲刺",
                    "综合项目冲刺",
                    "知识体系整理",
                    "知识体系整理",
                    "挑战性问题研究",
                    "挑战性问题研究",
                    "年度总结报告",
                    "成果展示与下次迭代规划",
                ],
            },
            Discipline.NATURAL_SCIENCE: {
                1: [
                    "经典力学：牛顿三定律",
                    "经典力学：能量守恒",
                    "经典力学：动量与碰撞",
                    "电磁学：电场直觉",
                    "电磁学：磁场与电磁感应",
                    "热力学：温度与熵",
                    "统计物理初步",
                    "量子力学概念：波粒二象性",
                    "量子力学：不确定性原理",
                    "狭义相对论",
                    "宇宙学入门",
                    "阶段总结：物理世界观",
                ],
                2: [
                    "计算物理入门：数值模拟",
                    "N体问题模拟",
                    "混沌理论",
                    "电磁学：麦克斯韦方程组",
                    "热力学第二定律深入",
                    "信息物理学：麦克斯韦妖",
                    "复杂系统科学",
                    "分形与自组织",
                    "量子计算基础",
                    "统计力学深入",
                    "凝聚态物理入门",
                    "阶段总结：计算科学",
                ],
                3: [
                    "天体物理入门",
                    "粒子物理标准模型",
                    "广义相对论",
                    "量子场论概念",
                    "神经科学基础",
                    "生物物理学入门",
                    "地球系统科学",
                    "气候建模入门",
                    "科学哲学",
                    "科技论文写作",
                    "前沿论文阅读",
                    "阶段总结：项目展示",
                ],
                4: [
                    "领域论文阅读与复现",
                    "前沿科学工具探索",
                    "科学研究项目",
                    "综合项目冲刺",
                    "综合项目冲刺",
                    "综合项目冲刺",
                    "知识体系整理",
                    "知识体系整理",
                    "开放科学问题探索",
                    "开放科学问题探索",
                    "年度总结报告",
                    "成果展示与下次迭代规划",
                ],
            },
            Discipline.COMPUTER_SCIENCE: {
                1: [
                    "Python基础：变量与数据类型",
                    "Python基础：控制流与函数",
                    "用Python解决数学问题",
                    "数据结构：数组与链表",
                    "数据结构：栈与队列",
                    "数据结构：哈希表",
                    "算法：排序与搜索",
                    "算法：递归思维",
                    "算法：动态规划入门",
                    "面向对象编程",
                    "Git版本控制",
                    "命令行与开发者工具",
                ],
                2: [
                    "计算机组成原理基础",
                    "操作系统概念：进程与线程",
                    "操作系统：内存管理",
                    "网络基础：TCP/IP",
                    "数据库基础：SQL",
                    "机器学习：线性回归",
                    "机器学习：分类算法",
                    "神经网络入门",
                    "深度学习框架基础",
                    "Web开发入门",
                    "API设计与REST",
                    "阶段总结：全栈项目",
                ],
                3: [
                    "编译原理直觉",
                    "并行计算基础",
                    "分布式系统入门",
                    "强化学习基础",
                    "自然语言处理入门",
                    "计算机视觉基础",
                    "系统设计初步",
                    "安全与密码学基础",
                    "区块链与去中心化",
                    "云计算与DevOps",
                    "技术论文阅读",
                    "阶段总结：综合项目",
                ],
                4: [
                    "AI前沿论文阅读与复现",
                    "前沿技术探索",
                    "开源项目贡献",
                    "综合项目冲刺",
                    "综合项目冲刺",
                    "综合项目冲刺",
                    "知识体系整理",
                    "知识体系整理",
                    "技术创新探索",
                    "技术创新探索",
                    "年度总结报告",
                    "成果展示与下次迭代规划",
                ],
            },
        }

        week_idx = min(week - 1, 11)  # 12周/阶段，取模
        phase_week = week_idx % 12

        try:
            return topics[discipline][phase][phase_week]
        except (KeyError, IndexError):
            return f"{Discipline.LABELS.get(discipline, '学习')} · 自主探索"

    def save_week_plan(self, week: int) -> List[dict]:
        """生成并保存一周计划"""
        plans = self.generate_week(week)
        data = []
        for plan in plans:
            d = {
                "date": plan.date.isoformat(),
                "tasks": [t.to_dict() for t in plan.tasks],
                "total_minutes": plan.total_minutes,
                "completion_rate": plan.completion_rate,
            }
            data.append(d)

        self.storage.save_json(f"week_{week:02d}_plan.json", data)
        return data

    def get_today_plan(self) -> DailyPlan:
        """获取今日计划"""
        today = date.today()
        start_date = self.storage.load_json("start_date.json", {}).get("date")
        if start_date:
            start_date = date.fromisoformat(start_date)
        else:
            start_date = today
            self.storage.save_json("start_date.json", {"date": start_date.isoformat()})

        # 计算当前是第几周
        days_diff = (today - start_date).days
        week = max(1, days_diff // 7 + 1)
        day_of_week = today.weekday()

        plans = self.generate_week(week, start_date)
        return plans[day_of_week]
