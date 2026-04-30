"""
Trisphere Core — 项目核心数据模型与配置
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta, date
from typing import List, Optional, Dict, Any
import json
import os


# ── 三学科枚举 ──────────────────────────────────────────────

class Discipline:
    MATH = "math"
    NATURAL_SCIENCE = "natural_science"
    COMPUTER_SCIENCE = "computer_science"

    ALL = [MATH, NATURAL_SCIENCE, COMPUTER_SCIENCE]

    LABELS = {
        MATH: "📐 数学",
        NATURAL_SCIENCE: "🔬 自然科学",
        COMPUTER_SCIENCE: "💻 计算机科学",
    }

    EMOJIS = {
        MATH: "📐",
        NATURAL_SCIENCE: "🔬",
        COMPUTER_SCIENCE: "💻",
    }


# ── 学习阶段 ──────────────────────────────────────────────

PHASES = {
    1: {"name": "奠基 · 底层操作系统", "months": "第1-3个月", "description": "建立三科核心概念与直觉"},
    2: {"name": "深化 · 三科交汇", "months": "第4-6个月", "description": "用数学建模自然，用代码验证理论"},
    3: {"name": "融通 · 创造整合", "months": "第7-9个月", "description": "跨学科实战项目，从学习到创造"},
    4: {"name": "突破 · 前沿探索", "months": "第10-12个月", "description": "阅读前沿论文，建立专家级认知"},
}


# ── 数据模型 ──────────────────────────────────────────────

@dataclass
class StudyTask:
    """单次学习任务"""
    id: str
    discipline: str
    title: str
    description: str
    duration_minutes: int
    resources: List[str] = field(default_factory=list)
    completed: bool = False
    completed_at: Optional[datetime] = None
    difficulty: int = 3  # 1-5
    phase: int = 1
    week: int = 1
    tags: List[str] = field(default_factory=list)

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


@dataclass
class DailyPlan:
    """每日学习计划"""
    date: date
    tasks: List[StudyTask] = field(default_factory=list)
    notes: str = ""
    total_minutes: int = 0
    completion_rate: float = 0.0

    def calculate_stats(self):
        if not self.tasks:
            return
        self.total_minutes = sum(t.duration_minutes for t in self.tasks)
        completed = sum(1 for t in self.tasks if t.completed)
        self.completion_rate = completed / len(self.tasks) * 100


@dataclass
class ReviewCard:
    """间隔重复记忆卡片"""
    id: str
    discipline: str
    question: str
    answer: str
    ease_factor: float = 2.5
    interval_days: int = 1
    repetitions: int = 0
    next_review: date = field(default_factory=date.today)
    last_review: Optional[date] = None
    phase: int = 1
    tags: List[str] = field(default_factory=list)

    def review(self, quality: int):
        """
        SM-2 算法核心
        quality: 0-5 (0=完全忘记, 5=完美回忆)
        """
        if quality < 3:
            self.repetitions = 0
            self.interval_days = 1
        else:
            if self.repetitions == 0:
                self.interval_days = 1
            elif self.repetitions == 1:
                self.interval_days = 6
            else:
                self.interval_days = round(self.interval_days * self.ease_factor)

            self.repetitions += 1

        self.ease_factor = max(
            1.3,
            self.ease_factor + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
        )

        self.last_review = date.today()
        self.next_review = date.today() + timedelta(days=self.interval_days)


@dataclass
class Project:
    """实战项目"""
    id: str
    title: str
    description: str
    disciplines: List[str]
    phase: int
    status: str = "planned"  # planned, in_progress, completed
    objectives: List[str] = field(default_factory=list)
    deliverables: List[str] = field(default_factory=list)
    resources: List[str] = field(default_factory=list)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    notes: str = ""


@dataclass
class KnowledgeNode:
    """知识图谱中的节点"""
    id: str
    title: str
    discipline: str
    description: str = ""
    connections: List[str] = field(default_factory=list)  # 关联节点ID
    mastery_level: float = 0.0  # 0.0 - 1.0
    phase: int = 1


# ── 学习统计 ──────────────────────────────────────────────

@dataclass
class StudyStats:
    """学习统计数据"""
    total_hours: float = 0.0
    total_tasks_completed: int = 0
    tasks_by_discipline: Dict[str, int] = field(default_factory=dict)
    cards_reviewed: int = 0
    projects_completed: int = 0
    streak_days: int = 0
    current_phase: int = 1
    start_date: date = field(default_factory=date.today)

    def to_dict(self):
        return {
            "total_hours": round(self.total_hours, 1),
            "total_tasks_completed": self.total_tasks_completed,
            "tasks_by_discipline": self.tasks_by_discipline,
            "cards_reviewed": self.cards_reviewed,
            "projects_completed": self.projects_completed,
            "streak_days": self.streak_days,
            "current_phase": self.current_phase,
            "start_date": self.start_date.isoformat(),
        }


# ── 持久化 ──────────────────────────────────────────────

class Storage:
    """数据持久化"""

    def __init__(self, data_dir: str = None):
        if data_dir is None:
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

    def _path(self, filename: str) -> str:
        return os.path.join(self.data_dir, filename)

    def save_json(self, filename: str, data: Any):
        with open(self._path(filename), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

    def load_json(self, filename: str, default: Any = None) -> Any:
        try:
            with open(self._path(filename), "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return default or {}
