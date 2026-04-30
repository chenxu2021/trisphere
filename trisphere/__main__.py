"""
Trisphere CLI — Master Math, Science & CS in 1 Year
"""

import sys
import io

# Fix Windows terminal encoding for Unicode/emoji
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import argparse
from datetime import date

from .core import Storage, Discipline, PHASES
from .learning_path.builder import LearningPathBuilder
from .spaced_repetition.engine import MemoryEngine
from .project_workshop.manager import ProjectWorkshop
from .ai_tutor.tutor import AITutor
from .dashboard.stats import StatsTracker
from .knowledge_graph.builder import KnowledgeGraph


def p(text=""):
    """Safe print that handles Unicode issues"""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode('ascii', 'replace').decode('ascii'))


def cmd_init(args):
    Storage().save_json("start_date.json", {"date": date.today().isoformat()})
    p("\n" + "=" * 52)
    p("         TRISPHERE INITIALIZATION")
    p("=" * 52)
    storage = Storage()
    p("\n[1/4] Creating learning path...")
    builder = LearningPathBuilder(storage)
    builder.get_today_plan()
    p("  OK - Learning path ready")
    p("\n[2/4] Generating memory cards...")
    engine = MemoryEngine(storage)
    engine.add_seed_cards()
    p("\n[3/4] Loading projects...")
    workshop = ProjectWorkshop(storage)
    workshop.add_seed_projects()
    p("\n[4/4] Building knowledge graph...")
    kg = KnowledgeGraph(storage)
    kg.add_seed_nodes()
    p("\n" + "=" * 52)
    p("Trisphere initialized successfully!")
    p(f"\nDate: {date.today()}")
    p("Try: python -m trisphere today")
    p("=" * 52)


def cmd_today(args):
    builder = LearningPathBuilder()
    plan = builder.get_today_plan()
    p("\n" + "=" * 52)
    p(f"  {plan.date} - Today's Plan")
    p("=" * 52)
    if not plan.tasks:
        p("\n  No tasks today! Rest or study freely.")
        return
    total_minutes = sum(t.duration_minutes for t in plan.tasks)
    p(f"\n  Total: {total_minutes} min ({total_minutes/60:.1f} hrs)")
    p()
    for task in plan.tasks:
        status = "[x]" if task.completed else "[ ]"
        disc_label = Discipline.LABELS.get(task.discipline, "")
        p(f"  {status} [{disc_label}] {task.title}")
        p(f"     {task.duration_minutes}min | {task.description}")
        p()
    p("Tip: Complete tasks with: trisphere task <id>")
    p("Tip: Review cards with: trisphere card review")


def cmd_week(args):
    week = args.week or (date.today().isocalendar()[1])
    builder = LearningPathBuilder()
    plans = builder.generate_week(week)
    phase = builder._get_phase(week)
    phase_info = PHASES.get(phase, {})
    p(f"\n{'=' * 52}")
    p(f"  Week {week:02d} - {phase_info.get('name', '')}")
    p(f"{'=' * 52}")
    for plan in plans:
        weekday = plan.date.strftime('%m/%d %a')
        completed = sum(1 for t in plan.tasks if t.completed)
        total = len(plan.tasks)
        bar = "#" * completed + "." * (total - completed) if total > 0 else ""
        p(f"  {weekday} | [{bar}] {completed}/{total}")
    p(f"\nDetails: trisphere report {week}")


def cmd_dashboard(args):
    tracker = StatsTracker()
    stats = tracker.get_study_stats()
    phase = PHASES.get(stats.current_phase, {})
    p("\n" + "=" * 52)
    p("         TRISPHERE DASHBOARD")
    p("=" * 52)
    p(f" Start date:   {stats.start_date}")
    p(f" Phase:        Phase {stats.current_phase}: {phase.get('name', '')}")
    p(f" Streak:       {stats.streak_days} days")
    p(f" Tasks done:   {stats.total_tasks_completed}")
    p(f" Hours:        {stats.total_hours} hrs")
    p(f" Projects:     {stats.projects_completed}")
    p(f" Cards:        {stats.cards_reviewed}")
    if stats.tasks_by_discipline:
        p()
        p(" Progress by subject:")
        for disc in Discipline.ALL:
            count = stats.tasks_by_discipline.get(disc, 0)
            label = Discipline.LABELS.get(disc, disc)
            bar = "#" * (count // 2) + "." * max(0, 10 - count // 2)
            p(f"  {label}: [{bar}] {count} tasks")
    p("=" * 52)


def cmd_report(args):
    week = args.week or (date.today().isocalendar()[1])
    tracker = StatsTracker()
    progress = tracker.get_weekly_progress(week)
    if "error" in progress:
        p(f"Warning: Week {week}: {progress['error']}")
        return
    phase_info = PHASES.get(progress["phase"], {})
    p(f"\n{'=' * 52}")
    p(f"  Week {week:02d} Report - {phase_info.get('name', '')}")
    p(f"{'=' * 52}")
    p(f"  Done: {progress['completed_tasks']}/{progress['total_tasks']}")
    p(f"  Rate: {progress['completion_rate']}%")
    p(f"\n  By subject:")
    for disc, data in progress["by_discipline"].items():
        label = Discipline.LABELS.get(disc, disc)
        rate = round(data["completed"] / data["total"] * 100, 1) if data["total"] > 0 else 0
        bar = "#" * (int(rate) // 10) + "." * max(0, 10 - int(rate) // 10)
        p(f"    {label}: [{bar}] {data['completed']}/{data['total']} ({rate}%)")
    p(f"{'=' * 52}")


def cmd_card(args):
    engine = MemoryEngine()
    if args.card_action == "list":
        due = engine.get_due_cards(limit=20)
        if not due:
            p("\nNo cards due for review today!")
            return
        p(f"\n{'=' * 52}")
        p(f"  Cards due ({len(due)})")
        p(f"{'=' * 52}")
        for card in due:
            p(f"\n  Q: {card.question}")
            p(f"  A: {card.answer}")
            p(f"  Next: {card.next_review} | Reps: {card.repetitions}")
        p()
    elif args.card_action == "add":
        question = input("  Question: ")
        answer = input("  Answer: ")
        p("  Subject: 1=Math 2=Science 3=CS")
        disc_choice = input("  Choice: ")
        disc_map = {"1": Discipline.MATH, "2": Discipline.NATURAL_SCIENCE, "3": Discipline.COMPUTER_SCIENCE}
        discipline = disc_map.get(disc_choice, Discipline.MATH)
        engine.add_card(question, answer, discipline)
        p("\nCard added!")
    elif args.card_action == "review":
        due = engine.get_due_cards(limit=10)
        if not due:
            p("\nAll cards reviewed!")
            return
        p(f"\n{'=' * 52}")
        p(f"  Review Session ({len(due)} cards)")
        p(f"{'=' * 52}")
        for i, card in enumerate(due, 1):
            p(f"\n--- Card {i}/{len(due)} ---")
            input(f"  Q: {card.question}\n  (Enter to reveal answer)")
            p(f"\n  A: {card.answer}")
            p(f"\n  How well did you remember?")
            quality = input(f"  0=forgot ~ 5=perfect [0-5]: ")
            try:
                quality = int(quality)
                quality = max(0, min(5, quality))
            except:
                quality = 3
            engine.review_card(card.id, quality)
            feedback = ["Forgot", "Hard", "Okay", "Good", "Great", "Perfect!"]
            p(f"  {feedback[quality]}")
        p(f"\nReview complete!")


def cmd_project(args):
    workshop = ProjectWorkshop()
    projects = workshop.projects
    if not projects:
        p("\nNo projects yet. Try: trisphere init")
        return
    p(f"\n{'=' * 52}")
    p("  TRISPHERE PROJECTS")
    p(f"{'=' * 52}")
    for pj in projects:
        status_map = {"planned": "[ ]", "in_progress": "[~]", "completed": "[x]"}
        disc_names = ", ".join(Discipline.LABELS.get(d, d) for d in pj.disciplines)
        p(f"\n  {status_map.get(pj.status, '[ ]')} {pj.title}")
        p(f"     {disc_names} | Phase {pj.phase}")
    p()


def cmd_ask(args):
    if not args.question:
        p("\nUsage: python -m trisphere ask \"your question\"")
        p("       python -m trisphere ask --math \"question\"")
        p("       --physics / --cs")
        return
    tutor = AITutor()
    question = " ".join(args.question)
    discipline = None
    if args.math:
        discipline = Discipline.MATH
    elif args.physics:
        discipline = Discipline.NATURAL_SCIENCE
    elif args.cs:
        discipline = Discipline.COMPUTER_SCIENCE
    response = tutor.ask(question, discipline=discipline)
    p(response)


def cmd_graph(args):
    kg = KnowledgeGraph()
    kg.display_graph_stats()
    cross = kg.get_cross_discipline_connections()
    if cross:
        p("\nCross-discipline connections:")
        for n1, n2 in cross[:10]:
            p(f"  {n1.title} <-> {n2.title}")


def cmd_web(args):
    """Launch the Trisphere web interface"""
    from .web.app import run_server
    run_server(host=args.host, port=args.port)


def main():
    parser = argparse.ArgumentParser(
        description="Trisphere - Master Math, Science & CS in 1 Year",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.set_defaults(func=lambda x: parser.print_help())
    subparsers = parser.add_subparsers(title="commands")

    p_init = subparsers.add_parser("init", help="Initialize project data")
    p_init.set_defaults(func=cmd_init)

    p_today = subparsers.add_parser("today", help="View today's study plan")
    p_today.set_defaults(func=cmd_today)

    p_week = subparsers.add_parser("week", help="View weekly plan")
    p_week.add_argument("week", type=int, nargs="?", default=None)
    p_week.set_defaults(func=cmd_week)

    p_dash = subparsers.add_parser("dashboard", aliases=["dash", "stats"], help="Study dashboard")
    p_dash.set_defaults(func=cmd_dashboard)

    p_report = subparsers.add_parser("report", help="Weekly report")
    p_report.add_argument("week", type=int, nargs="?", default=None)
    p_report.set_defaults(func=cmd_report)

    p_card = subparsers.add_parser("card", help="Memory card management")
    p_card.add_argument("card_action", choices=["list", "add", "review"])
    p_card.set_defaults(func=cmd_card)

    p_proj = subparsers.add_parser("project", aliases=["proj", "p"], help="Project management")
    p_proj.set_defaults(func=cmd_project)

    p_ask = subparsers.add_parser("ask", help="Ask AI tutor")
    p_ask.add_argument("question", nargs="*", help="Your question")
    p_ask.add_argument("--math", action="store_true", help="Math subject")
    p_ask.add_argument("--physics", action="store_true", help="Science subject")
    p_ask.add_argument("--cs", action="store_true", help="CS subject")
    p_ask.set_defaults(func=cmd_ask)

    p_graph = subparsers.add_parser("graph", help="Knowledge graph")
    p_graph.set_defaults(func=cmd_graph)

    p_web = subparsers.add_parser("web", help="Launch web interface")
    p_web.add_argument("--host", type=str, default="127.0.0.1", help="Host address")
    p_web.add_argument("--port", type=int, default=5000, help="Port number")
    p_web.set_defaults(func=cmd_web)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
