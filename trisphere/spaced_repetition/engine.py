"""
记忆引擎 — SM-2 算法 + 卡片管理系统
"""

from datetime import date, timedelta
from typing import List, Optional
import uuid
import random

from ..core import ReviewCard, Discipline, Storage


class MemoryEngine:
    """间隔重复记忆引擎"""

    def __init__(self, storage: Storage = None):
        self.storage = storage or Storage()
        self.cards: List[ReviewCard] = []
        self._load_cards()

    def _load_cards(self):
        """加载卡片数据"""
        data = self.storage.load_json("review_cards.json", [])
        self.cards = [ReviewCard(**card) for card in data]
        # 修复日期类型
        for card in self.cards:
            if isinstance(card.next_review, str):
                card.next_review = date.fromisoformat(card.next_review)
            if isinstance(card.last_review, str) and card.last_review:
                card.last_review = date.fromisoformat(card.last_review)

    def _save_cards(self):
        """保存卡片数据"""
        data = []
        for card in self.cards:
            d = {
                "id": card.id,
                "discipline": card.discipline,
                "question": card.question,
                "answer": card.answer,
                "ease_factor": card.ease_factor,
                "interval_days": card.interval_days,
                "repetitions": card.repetitions,
                "next_review": card.next_review.isoformat(),
                "last_review": card.last_review.isoformat() if card.last_review else None,
                "phase": card.phase,
                "tags": card.tags,
            }
            data.append(d)
        self.storage.save_json("review_cards.json", data)

    def add_card(self, question: str, answer: str, discipline: str,
                 phase: int = 1, tags: List[str] = None) -> ReviewCard:
        """添加新卡片"""
        card = ReviewCard(
            id=str(uuid.uuid4()),
            discipline=discipline,
            question=question,
            answer=answer,
            phase=phase,
            tags=tags or [],
        )
        self.cards.append(card)
        self._save_cards()
        return card

    def get_due_cards(self, discipline: str = None, limit: int = 10) -> List[ReviewCard]:
        """获取今日待复习卡片"""
        today = date.today()
        due = []

        for card in self.cards:
            if card.next_review > today:
                continue
            if discipline and card.discipline != discipline:
                continue
            due.append(card)

        # 按下次复习时间排序（最紧急的在前）
        due.sort(key=lambda c: (c.next_review - today).days)
        return due[:limit]

    def review_card(self, card_id: str, quality: int):
        """复习一张卡片"""
        for card in self.cards:
            if card.id == card_id:
                card.review(quality)
                self._save_cards()
                return card
        return None

    def add_seed_cards(self):
        """添加初始种子卡片"""
        seeds = [
            # ── 数学 ──
            ("导数的物理意义是什么？", "导数描述函数在某一点的瞬时变化率。物理上：速度 = 位置对时间的导数，加速度 = 速度对时间的导数。", Discipline.MATH, 1, ["微积分"]),
            ("积分与导数的关系是什么？", "积分是导数的逆运算。微积分基本定理：∫ₐᵇ f(x)dx = F(b)-F(a)，其中 F'(x)=f(x)。", Discipline.MATH, 1, ["微积分"]),
            ("什么是特征向量和特征值？", "对于方阵A，若存在非零向量v使得Av=λv，则v是A的特征向量，λ是对应的特征值。特征向量在变换后方向不变，仅缩放λ倍。", Discipline.MATH, 2, ["线性代数"]),
            ("中心极限定理讲什么？", "大量独立随机变量之和的分布趋近于正态分布，无论原始变量是什么分布。这是统计学的基石定理。", Discipline.MATH, 1, ["概率"]),
            ("什么是梯度？", "梯度是一个向量，指向函数在某点上升最快的方向，其模等于方向导数的最大值。∇f = (∂f/∂x, ∂f/∂y, ∂f/∂z)", Discipline.MATH, 2, ["多变量微积分"]),

            # ── 自然科学 ──
            ("牛顿第二定律的内容？", "F = ma。物体加速度与合力成正比，与质量成反比，方向与合力方向相同。", Discipline.NATURAL_SCIENCE, 1, ["经典力学"]),
            ("热力学第二定律的熵表述？", "孤立系统的熵永不减少。ΔS ≥ 0。熵是系统无序度的度量，自然过程总是朝着熵增加的方向进行。", Discipline.NATURAL_SCIENCE, 1, ["热力学"]),
            ("波粒二象性是什么？", "微观粒子（如电子、光子）同时具有波动性和粒子性。无法用经典物理完全描述，只能用概率波（波函数）描述。", Discipline.NATURAL_SCIENCE, 1, ["量子力学"]),
            ("E=mc² 的含义？", "质量和能量等价。质能方程 E=mc²，c是光速。极小的质量可以转化为巨大的能量（原子弹、核电站的原理）。", Discipline.NATURAL_SCIENCE, 1, ["相对论"]),
            ("麦克斯韦方程组统一了什么？", "统一了电学和磁学，预言了电磁波的存在。四个方程描述了电荷如何产生电场、电流如何产生磁场，以及变化的磁场如何产生电场。", Discipline.NATURAL_SCIENCE, 2, ["电磁学"]),

            # ── 计算机科学 ──
            ("时间复杂度和空间复杂度是什么？", "时间复杂度：算法运行时间随输入规模增长的增长率。空间复杂度：算法占用的额外内存空间。都用大O表示法描述上界。", Discipline.COMPUTER_SCIENCE, 1, ["算法"]),
            ("什么是递归？", "函数调用自身的编程技巧。必须有：1) 基准情况（停止条件）；2) 递归情况（向基准推进）。如：斐波那契数列、树的遍历。", Discipline.COMPUTER_SCIENCE, 1, ["算法思维"]),
            ("哈希表为什么查询快？", "通过哈希函数将key直接映射到数组索引，理想情况下O(1)时间复杂度。冲突用链地址法或开放地址法解决。", Discipline.COMPUTER_SCIENCE, 1, ["数据结构"]),
            ("什么是动态规划？", "将复杂问题分解成重叠子问题，通过记忆化避免重复计算。核心要素：最优子结构 + 重叠子问题。经典：背包问题、最短路径。", Discipline.COMPUTER_SCIENCE, 1, ["算法"]),
            ("神经网络的本质是什么？", "多层非线性函数的组合。每一层对输入做线性变换（Wx+b）然后通过激活函数引入非线性。理论上可以逼近任何连续函数。", Discipline.COMPUTER_SCIENCE, 2, ["机器学习"]),

            # ── 跨学科 ──
            ("为什么说'数学是科学的语言'？", "物理定律用微分方程描述，机器学习用线性代数实现，信息论用概率论奠基。数学提供了精确描述自然和计算的通用框架。", Discipline.MATH, 1, ["跨学科"]),
            ("信息熵和热力学熵有什么联系？", "都测量'不确定性/无序度'。香农信息熵 H=-Σp·log(p) 与玻尔兹曼熵 S=k·ln(W) 在数学形式上同构。信息就是负熵。", Discipline.NATURAL_SCIENCE, 2, ["跨学科"]),
        ]

        for q, a, d, p, tags in seeds:
            self.add_card(q, a, d, p, tags)

        print(f"✅ 已添加 {len(seeds)} 张初始记忆卡片")
