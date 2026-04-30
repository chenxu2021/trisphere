"""
学习统计 & 数据看板 — 追踪与分析学习数据
"""

from datetime import date, datetime, timedelta
from typing import List, Dict, Optional
from collections import defaultdict

from ..core import StudyTask, DailyPlan, StudyStats, Discipline, PHASES, Storage


class StatsTracker:
    """学习数据追踪器"""

    def __init__(self, storage: Storage = None):
        self.storage = storage or Storage()

    def load_week_plan(self, week: int) -> List[dict]:
        return self.storage.load_json(f"week_{week:02d}_plan.json", [])

    def load_all_plans(self) -> Dict[int, List[dict]]:
        """加载所有周的计划"""
        all_plans = {}
        for w in range(1, 53):
            data = self.load_week_plan(w)
            if data:
                all_plans[w] = data
        return all_plans

    def get_study_stats(self) -> StudyStats:
        """生成学习统计"""
        stats = StudyStats()
        start_data = self.storage.load_json("start_date.json", {})
        if start_data.get("date"):
            stats.start_date = date.fromisoformat(start_data["date"])

        all_plans = self.load_all_plans()
        by_discipline = defaultdict(int)

        for week, week_plans in all_plans.items():
            for day_plan in week_plans:
                for task in day_plan.get("tasks", []):
                    if task.get("completed"):
                        stats.total_tasks_completed += 1
                        disc = task.get("discipline", "unknown")
                        by_discipline[disc] += 1

        stats.tasks_by_discipline = dict(by_discipline)
        stats.total_hours = stats.total_tasks_completed * 1.5  # 平均1.5h/任务
        stats.streak_days = self._calculate_streak()

        return stats

    def _calculate_streak(self) -> int:
        """计算连续学习天数"""
        all_plans = self.load_all_plans()
        dates = []
        for week, week_plans in all_plans.items():
            for day_plan in week_plans:
                task_count = sum(
                    1 for t in day_plan.get("tasks", [])
                    if t.get("completed")
                )
                if task_count > 0:
                    dates.append(date.fromisoformat(day_plan["date"]))

        if not dates:
            return 0

        dates.sort(reverse=True)
        streak = 1
        for i in range(len(dates) - 1):
            if (dates[i] - dates[i + 1]).days == 1:
                streak += 1
            else:
                break
        return streak

    def get_weekly_progress(self, week: int) -> Dict:
        """获取某周的进度报告"""
        plan_data = self.load_week_plan(week)
        if not plan_data:
            return {"week": week, "error": "未找到计划数据"}

        total_tasks = 0
        completed_tasks = 0
        by_discipline = defaultdict(lambda: {"total": 0, "completed": 0})

        for day in plan_data:
            for task in day.get("tasks", []):
                total_tasks += 1
                disc = task.get("discipline", "unknown")
                by_discipline[disc]["total"] += 1
                if task.get("completed"):
                    completed_tasks += 1
                    by_discipline[disc]["completed"] += 1

        progress = {
            "week": week,
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "completion_rate": round(completed_tasks / total_tasks * 100, 1) if total_tasks > 0 else 0,
            "by_discipline": dict(by_discipline),
            "phase": self._get_phase(week),
        }

        return progress

    def _get_phase(self, week: int) -> int:
        if week <= 12:
            return 1
        elif week <= 24:
            return 2
        elif week <= 36:
            return 3
        else:
            return 4

    def display_dashboard(self):
        """终端显示学习看板"""
        stats = self.get_study_stats()
        phase = PHASES.get(stats.current_phase, {})

        print("\n" + "=" * 52)
        print("         🌐 TRISPHERE 学习看板")
        print("=" * 52)
        print(f" 📅 开始日期:   {stats.start_date}")
        print(f" 🎯 当前阶段:   Phase {stats.current_phase}: {phase.get('name', '')}")
        print(f" 🔥 连续学习:   {stats.streak_days} 天")
        print(f" ✅ 完成任务:   {stats.total_tasks_completed}")
        print(f" ⏱  总学习时:   {stats.total_hours} 小时")
        print(f" 📊 项目完成:   {stats.projects_completed}")
        print(f" 🃏 复习卡片:   {stats.cards_reviewed}")

        if stats.tasks_by_discipline:
            print()
            print(" 📚 各学科进度:")
            for disc in Discipline.ALL:
                count = stats.tasks_by_discipline.get(disc, 0)
                label = Discipline.LABELS.get(disc, disc)
                emoji = Discipline.EMOJIS.get(disc, "📖")
                bar = "▓" * (count // 2) + "░" * max(0, 10 - count // 2)
                print(f"    {emoji} {label}: {bar} {count}个任务")

        print("=" * 52)

    def display_week_report(self, week: int):
        """显示周报"""
        progress = self.get_weekly_progress(week)

        if "error" in progress:
            print(f"⚠️  第{week}周: {progress['error']}")
            return

        phase_info = PHASES.get(progress["phase"], {})
        print(f"\n{'=' * 52}")
        print(f"   📋 第 {week:02d} 周报告 · {phase_info.get('name', '')}")
        print(f"{'=' * 52}")
        print(f"   ✅ 完成: {progress['completed_tasks']}/{progress['total_tasks']}")
        print(f"   📈 完成率: {progress['completion_rate']}%")

        print(f"\n   📚 学科分布:")
        for disc, data in progress["by_discipline"].items():
            label = Discipline.LABELS.get(disc, disc)
            rate = round(data["completed"] / data["total"] * 100, 1) if data["total"] > 0 else 0
            bar = "▓" * (int(rate) // 10) + "░" * max(0, 10 - int(rate) // 10)
            print(f"      {label}: [{bar}] {data['completed']}/{data['total']} ({rate}%)")

        print(f"{'=' * 52}")

    def export_summary(self) -> str:
        """导出学习总结为 Markdown"""
        stats = self.get_study_stats()
        phase = PHASES.get(stats.current_phase, {})

        md = f"""# 🌐 Trisphere 学习总结报告

> 生成日期: {date.today().isoformat()}

## 概览

| 指标 | 数据 |
|------|------|
| 📅 开始日期 | {stats.start_date} |
| 🎯 当前阶段 | Phase {stats.current_phase}: {phase.get('name', '')} |
| 🔥 连续学习 | {stats.streak_days} 天 |
| ✅ 完成任务 | {stats.total_tasks_completed} |
| ⏱ 总学习时长 | {stats.total_hours} 小时 |

## 学科进度

"""
        for disc in Discipline.ALL:
            count = stats.tasks_by_discipline.get(disc, 0)
            label = Discipline.LABELS.get(disc, disc)
            md += f"- {label}: {count} 个任务\n"

        md += """
## 下一步计划

- [ ] 复习待复习的 Anki 卡片
- [ ] 查看今日学习任务
- [ ] 更新项目进度
"""
        return md
