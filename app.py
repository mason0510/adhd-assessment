"""
ADHD自评问卷收集系统
基于成人ADHD自评量表 + 行为模式分析
"""
import sqlite3
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'assessments.db')

def init_db():
    """初始化数据库"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER,
            -- Part 1: 注意力与执行力 (6题)
            q1_task_completion INTEGER,
            q2_deadline INTEGER,
            q3_start_difficulty INTEGER,
            q4_restless INTEGER,
            q5_forget INTEGER,
            q6_plan_change INTEGER,
            -- Part 2: 刺激寻求 (5题)
            q7_high_risk INTEGER,
            q8_boring_life INTEGER,
            q9_impulsive INTEGER,
            q10_need_stimulation INTEGER,
            q11_addiction INTEGER,
            -- Part 3: 情绪与自我认知 (5题)
            q12_mood_swing INTEGER,
            q13_guilt INTEGER,
            q14_underperform INTEGER,
            q15_waste_talent INTEGER,
            q16_future_anxiety INTEGER,
            -- Part 4: 工作与生活模式 (5题)
            q17_hate_routine INTEGER,
            q18_hyperfocus INTEGER,
            q19_no_interest_no_focus INTEGER,
            q20_ideas_no_action INTEGER,
            q21_messy_but_know INTEGER,
            -- Part 5: 童年回顾 (4题)
            q22_childhood_restless INTEGER,
            q23_childhood_grades INTEGER,
            q24_childhood_daydream INTEGER,
            q25_childhood_forget INTEGER,
            -- Part 6: 补充问题
            q26_best_time TEXT,
            q27_focus_duration TEXT,
            q28_longest_impulse TEXT,
            q29_flow_activity TEXT,
            -- 元数据
            total_score INTEGER,
            part1_score INTEGER,
            part2_score INTEGER,
            part3_score INTEGER,
            part4_score INTEGER,
            part5_score INTEGER,
            submitted_at TEXT,
            analysis TEXT
        )
    ''')
    conn.commit()
    conn.close()

def calculate_scores(data):
    """计算各部分得分"""
    part1_keys = ['q1_task_completion', 'q2_deadline', 'q3_start_difficulty',
                  'q4_restless', 'q5_forget', 'q6_plan_change']
    part2_keys = ['q7_high_risk', 'q8_boring_life', 'q9_impulsive',
                  'q10_need_stimulation', 'q11_addiction']
    part3_keys = ['q12_mood_swing', 'q13_guilt', 'q14_underperform',
                  'q15_waste_talent', 'q16_future_anxiety']
    part4_keys = ['q17_hate_routine', 'q18_hyperfocus', 'q19_no_interest_no_focus',
                  'q20_ideas_no_action', 'q21_messy_but_know']
    part5_keys = ['q22_childhood_restless', 'q23_childhood_grades',
                  'q24_childhood_daydream', 'q25_childhood_forget']

    part1 = sum(data.get(k, 0) for k in part1_keys)
    part2 = sum(data.get(k, 0) for k in part2_keys)
    part3 = sum(data.get(k, 0) for k in part3_keys)
    part4 = sum(data.get(k, 0) for k in part4_keys)
    part5 = sum(data.get(k, 0) for k in part5_keys)
    total = part1 + part2 + part3 + part4 + part5

    return {
        'part1_score': part1,
        'part2_score': part2,
        'part3_score': part3,
        'part4_score': part4,
        'part5_score': part5,
        'total_score': total
    }

def generate_analysis(scores, data):
    """生成初步分析"""
    total = scores['total_score']
    analysis = []

    # 总分评估 (满分125)
    if total >= 100:
        analysis.append("总分较高，建议进行专业ADHD评估")
    elif total >= 75:
        analysis.append("总分中高，存在明显ADHD倾向特征")
    elif total >= 50:
        analysis.append("总分中等，有部分ADHD相关特征")
    else:
        analysis.append("总分较低，ADHD可能性较小")

    # 各维度分析
    if scores['part1_score'] >= 24:  # 满分30
        analysis.append("注意力/执行力：显著困难")
    if scores['part2_score'] >= 20:  # 满分25
        analysis.append("刺激寻求：高风险偏好倾向")
    if scores['part3_score'] >= 20:  # 满分25
        analysis.append("情绪波动：明显不稳定")
    if scores['part4_score'] >= 20:  # 满分25
        analysis.append("工作模式：非典型，需要灵活性")
    if scores['part5_score'] >= 16:  # 满分20
        analysis.append("童年症状：存在早期迹象")

    return " | ".join(analysis)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/submit', methods=['POST'])
def submit_assessment():
    try:
        data = request.get_json()
        scores = calculate_scores(data)
        analysis = generate_analysis(scores, data)

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            INSERT INTO assessments (
                name, age,
                q1_task_completion, q2_deadline, q3_start_difficulty,
                q4_restless, q5_forget, q6_plan_change,
                q7_high_risk, q8_boring_life, q9_impulsive,
                q10_need_stimulation, q11_addiction,
                q12_mood_swing, q13_guilt, q14_underperform,
                q15_waste_talent, q16_future_anxiety,
                q17_hate_routine, q18_hyperfocus, q19_no_interest_no_focus,
                q20_ideas_no_action, q21_messy_but_know,
                q22_childhood_restless, q23_childhood_grades,
                q24_childhood_daydream, q25_childhood_forget,
                q26_best_time, q27_focus_duration, q28_longest_impulse, q29_flow_activity,
                total_score, part1_score, part2_score, part3_score, part4_score, part5_score,
                submitted_at, analysis
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('name', ''),
            data.get('age', 0),
            data.get('q1_task_completion', 0),
            data.get('q2_deadline', 0),
            data.get('q3_start_difficulty', 0),
            data.get('q4_restless', 0),
            data.get('q5_forget', 0),
            data.get('q6_plan_change', 0),
            data.get('q7_high_risk', 0),
            data.get('q8_boring_life', 0),
            data.get('q9_impulsive', 0),
            data.get('q10_need_stimulation', 0),
            data.get('q11_addiction', 0),
            data.get('q12_mood_swing', 0),
            data.get('q13_guilt', 0),
            data.get('q14_underperform', 0),
            data.get('q15_waste_talent', 0),
            data.get('q16_future_anxiety', 0),
            data.get('q17_hate_routine', 0),
            data.get('q18_hyperfocus', 0),
            data.get('q19_no_interest_no_focus', 0),
            data.get('q20_ideas_no_action', 0),
            data.get('q21_messy_but_know', 0),
            data.get('q22_childhood_restless', 0),
            data.get('q23_childhood_grades', 0),
            data.get('q24_childhood_daydream', 0),
            data.get('q25_childhood_forget', 0),
            data.get('q26_best_time', ''),
            data.get('q27_focus_duration', ''),
            data.get('q28_longest_impulse', ''),
            data.get('q29_flow_activity', ''),
            scores['total_score'],
            scores['part1_score'],
            scores['part2_score'],
            scores['part3_score'],
            scores['part4_score'],
            scores['part5_score'],
            datetime.now().isoformat(),
            analysis
        ))
        conn.commit()
        assessment_id = c.lastrowid
        conn.close()

        return jsonify({
            'success': True,
            'id': assessment_id,
            'scores': scores,
            'analysis': analysis
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/results')
def get_results():
    """获取所有评估结果"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM assessments ORDER BY submitted_at DESC')
    rows = c.fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route('/result')
@app.route('/result/<int:assessment_id>')
def show_result(assessment_id=None):
    """显示评估结果页面"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    if assessment_id:
        c.execute('SELECT * FROM assessments WHERE id = ?', (assessment_id,))
    else:
        # 获取最新的评估结果
        c.execute('SELECT * FROM assessments ORDER BY submitted_at DESC LIMIT 1')

    row = c.fetchone()
    conn.close()

    if row:
        return render_template('result.html', data=dict(row))
    else:
        return "没有找到评估记录", 404

if __name__ == '__main__':
    init_db()
    print("ADHD自评问卷系统启动中...")
    print("访问 http://localhost:5003")
    app.run(host='0.0.0.0', port=5003, debug=True)
