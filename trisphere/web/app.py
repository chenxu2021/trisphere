"""
Trisphere Web App — Flask 驱动的学习管理界面
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from flask import Flask, jsonify, request
from datetime import date, datetime

from ..core import Storage, Discipline, PHASES
from ..learning_path.builder import LearningPathBuilder
from ..spaced_repetition.engine import MemoryEngine
from ..project_workshop.manager import ProjectWorkshop
from ..ai_tutor.tutor import AITutor
from ..dashboard.stats import StatsTracker
from ..knowledge_graph.builder import KnowledgeGraph
from ..curriculum.loader import CurriculumLoader

app = Flask(__name__)
app.config['SECRET_KEY'] = 'trisphere-secret-key'


# ── Serve index.html (raw, no Jinja2 — Vue.js uses {{ }}) ──

@app.route('/')
def index():
    """Serve the Vue.js SPA without Jinja2 processing"""
    template_path = os.path.join(os.path.dirname(__file__), 'templates', 'index.html')
    with open(template_path, 'r', encoding='utf-8') as f:
        return f.read()


# ── API Routes ──────────────────────────────────────────

@app.route('/api/dashboard')
def api_dashboard():
    tracker = StatsTracker()
    stats = tracker.get_study_stats()
    phase = PHASES.get(stats.current_phase, {})

    # Today's plan
    builder = LearningPathBuilder()
    plan = builder.get_today_plan()
    today_tasks = []
    for task in plan.tasks:
        today_tasks.append({
            'id': task.id,
            'title': task.title,
            'description': task.description,
            'discipline': task.discipline,
            'discipline_label': Discipline.LABELS.get(task.discipline, ''),
            'discipline_emoji': Discipline.EMOJIS.get(task.discipline, '📖'),
            'duration': task.duration_minutes,
            'completed': task.completed,
            'difficulty': task.difficulty,
        })

    return jsonify({
        'stats': stats.to_dict(),
        'phase_name': phase.get('name', ''),
        'phase_description': phase.get('description', ''),
        'today_tasks': today_tasks,
        'date': date.today().isoformat(),
    })


@app.route('/api/week/<int:week>')
def api_week(week):
    builder = LearningPathBuilder()
    plans = builder.generate_week(week)

    week_data = []
    for plan in plans:
        tasks = []
        for task in plan.tasks:
            tasks.append({
                'id': task.id,
                'title': task.title,
                'description': task.description,
                'discipline': task.discipline,
                'discipline_label': Discipline.LABELS.get(task.discipline, ''),
                'discipline_emoji': Discipline.EMOJIS.get(task.discipline, '📖'),
                'duration': task.duration_minutes,
                'completed': task.completed,
                'difficulty': task.difficulty,
            })
        week_data.append({
            'date': plan.date.isoformat(),
            'weekday': plan.date.strftime('%A'),
            'weekday_cn': ['一', '二', '三', '四', '五', '六', '日'][plan.date.weekday()],
            'tasks': tasks,
            'total_minutes': plan.total_minutes,
            'completion_rate': plan.completion_rate,
        })

    phase = builder._get_phase(week)
    phase_info = PHASES.get(phase, {})
    today = date.today()

    return jsonify({
        'week': week,
        'phase': phase,
        'phase_name': phase_info.get('name', ''),
        'phase_description': phase_info.get('description', ''),
        'days': week_data,
        'is_current_week': week == today.isocalendar()[1],
    })


@app.route('/api/projects')
def api_projects():
    workshop = ProjectWorkshop()
    projects = []
    for p in workshop.projects:
        projects.append({
            'id': p.id,
            'title': p.title,
            'description': p.description,
            'disciplines': [{'key': d, 'label': Discipline.LABELS.get(d, d), 'emoji': Discipline.EMOJIS.get(d, '')} for d in p.disciplines],
            'phase': p.phase,
            'status': p.status,
            'objectives': p.objectives,
            'deliverables': p.deliverables,
        })

    return jsonify({'projects': projects})


@app.route('/api/cards')
def api_cards():
    engine = MemoryEngine()
    due = engine.get_due_cards(limit=50)
    cards = []
    for card in due:
        cards.append({
            'id': card.id,
            'question': card.question,
            'answer': card.answer,
            'discipline': card.discipline,
            'discipline_label': Discipline.LABELS.get(card.discipline, ''),
            'discipline_emoji': Discipline.EMOJIS.get(card.discipline, '📖'),
            'next_review': card.next_review.isoformat(),
            'repetitions': card.repetitions,
            'ease_factor': round(card.ease_factor, 2),
            'interval_days': card.interval_days,
        })

    return jsonify({'cards': cards, 'total': len(cards)})


@app.route('/api/cards/add', methods=['POST'])
def api_cards_add():
    data = request.json
    engine = MemoryEngine()
    card = engine.add_card(
        question=data['question'],
        answer=data['answer'],
        discipline=data['discipline'],
    )
    return jsonify({'success': True, 'card_id': card.id})


@app.route('/api/cards/review', methods=['POST'])
def api_cards_review():
    data = request.json
    engine = MemoryEngine()
    card = engine.review_card(data['card_id'], int(data['quality']))
    if card:
        return jsonify({'success': True})
    return jsonify({'success': False}), 404


@app.route('/api/graph')
def api_graph():
    kg = KnowledgeGraph()
    nodes = []
    for n in kg.nodes.values():
        nodes.append({
            'id': n.id,
            'title': n.title,
            'discipline': n.discipline,
            'discipline_label': Discipline.LABELS.get(n.discipline, ''),
            'discipline_emoji': Discipline.EMOJIS.get(n.discipline, '📖'),
            'mastery_level': n.mastery_level,
            'phase': n.phase,
            'connections': n.connections,
        })

    return jsonify({'nodes': nodes})


@app.route('/api/init', methods=['POST'])
def api_init():
    """Re-initialize seed data"""
    from ..core import Storage
    storage = Storage()
    builder = LearningPathBuilder(storage)
    builder.get_today_plan()
    engine = MemoryEngine(storage)
    engine.add_seed_cards()
    workshop = ProjectWorkshop(storage)
    workshop.add_seed_projects()
    kg = KnowledgeGraph(storage)
    kg.add_seed_nodes()
    return jsonify({'success': True})


@app.route('/api/report/<int:week>')
def api_report(week):
    tracker = StatsTracker()
    progress = tracker.get_weekly_progress(week)
    if 'error' in progress:
        return jsonify({'error': progress['error']}), 404

    phase_info = PHASES.get(progress['phase'], {})
    by_discipline = {}
    for disc, data in progress['by_discipline'].items():
        by_discipline[disc] = {
            'label': Discipline.LABELS.get(disc, disc),
            'emoji': Discipline.EMOJIS.get(disc, '📖'),
            'total': data['total'],
            'completed': data['completed'],
            'rate': round(data['completed'] / data['total'] * 100, 1) if data['total'] > 0 else 0,
        }

    return jsonify({
        'week': week,
        'phase': progress['phase'],
        'phase_name': phase_info.get('name', ''),
        'total_tasks': progress['total_tasks'],
        'completed_tasks': progress['completed_tasks'],
        'completion_rate': progress['completion_rate'],
        'by_discipline': by_discipline,
    })


@app.route('/api/curriculum/<discipline>/<int:week>')
def api_curriculum(discipline, week):
    """获取某学科某周的详细课程内容"""
    loader = CurriculumLoader()
    entry = loader.get_entry(discipline, week)
    if entry is None:
        return jsonify({'error': '课程未找到'}), 404
    return jsonify(entry.to_dict())


@app.route('/api/curriculum/week/<int:week>')
def api_curriculum_week(week):
    """获取一整周的跨学科课程内容"""
    loader = CurriculumLoader()
    entries = loader.get_entries_for_week(week)
    return jsonify({
        'week': week,
        'entries': [e.to_dict() for e in entries],
    })


@app.route('/api/ask', methods=['POST'])
def api_ask():
    data = request.json
    tutor = AITutor()
    response = tutor.ask(
        question=data['question'],
        discipline=data.get('discipline'),
        phase=data.get('phase'),
    )
    return jsonify({'response': response})


def run_server(host='127.0.0.1', port=5000, debug=True):
    """Start the Trisphere web server"""
    print(f"\n{'=' * 48}")
    print(f"  🌐 Trisphere Web Interface")
    print(f"  {'=' * 48}")
    print(f"  Open in browser: http://{host}:{port}")
    print(f"  {'=' * 48}")
    print(f"  Press Ctrl+C to stop the server\n")
    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    run_server()
