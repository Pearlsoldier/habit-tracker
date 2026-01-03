from flask import Flask, render_template, request, jsonify, redirect, url_for
from database import (
    get_monthly_goal,
    get_daily_tasks_by_month,
    add_monthly_goal,
    add_daily_task,
    toggle_task_completion
)

app = Flask(__name__)

@app.route('/')
def index():
    """トップページ - 2025年1月のカレンダーを表示"""
    goal = get_monthly_goal('2025-01-01')
    
    if goal:
        tasks = get_daily_tasks_by_month(goal['id'])
    else:
        goal = None
        tasks = []
    
    return render_template('index.html', goal=goal, tasks=tasks)

@app.route('/add_goal', methods=['POST'])
def add_goal():
    """月の目標を追加"""
    year_month = request.form['year_month']
    goal_text = request.form['goal_text']
    
    add_monthly_goal(year_month, goal_text)
    
    return redirect(url_for('index'))

@app.route('/add_task', methods=['POST'])
def add_task():
    """タスクを追加"""
    monthly_goal_id = int(request.form['monthly_goal_id'])
    day = int(request.form['day'])
    task_text = request.form['task_text']
    
    add_daily_task(monthly_goal_id, day, task_text, False)
    
    return redirect(url_for('index'))

@app.route('/toggle/<int:task_id>', methods=['POST'])
def toggle(task_id):
    """タスクの達成状態を切り替え"""
    new_status = toggle_task_completion(task_id)
    return jsonify({'success': True, 'is_completed': new_status})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)