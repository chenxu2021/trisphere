"""
Curriculum Loader — 从 JSON 数据文件加载课程内容
"""

from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any
import json
import os


@dataclass
class KnowledgePoint:
    """单个知识点"""
    title: str
    description: str = ""
    depth: str = "core"  # core | advanced | optional


@dataclass
class Resource:
    """推荐学习资源"""
    type: str  # video | article | book | interactive
    title: str
    url: str = ""
    duration_minutes: int = 0
    note: str = ""


@dataclass
class Exercise:
    """练习题"""
    level: str  # easy | core | challenge
    question: str
    hint: str = ""
    solution: str = ""


@dataclass
class CodeExperiment:
    """代码实验"""
    title: str
    description: str
    language: str = "python"
    starter_code: str = ""
    expected_output: str = ""


@dataclass
class CurriculumEntry:
    """一个完整的课程条目（某学科某周的课程）"""
    week: int
    discipline: str
    phase: int
    title: str
    overview: str = ""
    knowledge_points: List[KnowledgePoint] = field(default_factory=list)
    resources: List[Resource] = field(default_factory=list)
    exercises: List[Exercise] = field(default_factory=list)
    code_experiments: List[CodeExperiment] = field(default_factory=list)
    review_questions: List[str] = field(default_factory=list)
    connected_disciplines: List[str] = field(default_factory=list)
    estimated_minutes: int = 120

    def to_dict(self):
        return {
            "week": self.week,
            "discipline": self.discipline,
            "phase": self.phase,
            "title": self.title,
            "overview": self.overview,
            "knowledge_points": [asdict(kp) for kp in self.knowledge_points],
            "resources": [asdict(r) for r in self.resources],
            "exercises": [asdict(e) for e in self.exercises],
            "code_experiments": [asdict(ce) for ce in self.code_experiments],
            "review_questions": self.review_questions,
            "connected_disciplines": self.connected_disciplines,
            "estimated_minutes": self.estimated_minutes,
        }


class CurriculumLoader:
    """从 curriculum/ 目录加载课程内容"""

    def __init__(self, data_dir: str = None):
        if data_dir is None:
            data_dir = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "data"
            )
        self.data_dir = data_dir
        self._cache: dict = {}

    def _load_file(self, filepath: str) -> Optional[dict]:
        """加载单个 JSON 文件"""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"[Curriculum] 警告: 无法加载 {filepath}: {e}")
            return None

    def _make_dataclass(self, cls: type, data: dict) -> object:
        """安全创建 dataclass 实例，过滤掉不匹配的字段"""
        valid_fields = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered)

    def _parse_entry(self, data: dict) -> Optional[CurriculumEntry]:
        """将 JSON dict 解析为 CurriculumEntry（处理嵌套 dataclass）"""
        if data is None:
            return None
        knowledge_points = [self._make_dataclass(KnowledgePoint, kp) for kp in data.pop("knowledge_points", [])]
        resources = [self._make_dataclass(Resource, r) for r in data.pop("resources", [])]
        exercises = [self._make_dataclass(Exercise, e) for e in data.pop("exercises", [])]
        code_experiments = [self._make_dataclass(CodeExperiment, ce) for ce in data.pop("code_experiments", [])]
        return CurriculumEntry(
            knowledge_points=knowledge_points,
            resources=resources,
            exercises=exercises,
            code_experiments=code_experiments,
            **data,
        )

    def get_entry(self, discipline: str, week: int) -> Optional[CurriculumEntry]:
        """获取某学科某周的课程"""
        cache_key = f"{discipline}_{week}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        filepath = os.path.join(self.data_dir, discipline, f"week_{week:02d}.json")
        data = self._load_file(filepath)
        if data is None:
            return None

        entry = self._parse_entry(data)
        self._cache[cache_key] = entry
        return entry

    def get_entries_for_week(self, week: int) -> List[CurriculumEntry]:
        """获取某周三门学科的全部课程"""
        entries = []
        for discipline in ["math", "natural_science", "computer_science"]:
            entry = self.get_entry(discipline, week)
            if entry:
                entries.append(entry)
        return entries

    def get_entries_for_phase(self, phase: int) -> dict:
        """获取某个阶段的全部课程（按学科分组）"""
        start_week = (phase - 1) * 12 + 1
        end_week = phase * 12
        result = {}
        for discipline in ["math", "natural_science", "computer_science"]:
            entries = []
            for w in range(start_week, end_week + 1):
                entry = self.get_entry(discipline, w)
                if entry:
                    entries.append(entry)
            result[discipline] = entries
        return result
