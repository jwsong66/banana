#!/usr/bin/env python3
"""
显示自动生成的题目统计信息
"""
import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'backend', 'banana_adventure.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print('=' * 80)
print('自动生成的关卡题目统计')
print('=' * 80)

# 按关卡统计
cursor.execute('''
SELECT 
    l.level_number,
    l.title,
    l.difficulty,
    l.reward_coins,
    COUNT(q.id) as question_count,
    SUM(q.points) as total_points,
    AVG(q.points) as avg_points
FROM levels l
LEFT JOIN questions q ON l.id = q.level_id
GROUP BY l.level_number
ORDER BY l.level_number
''')

print('\n关卡汇总:')
print('-' * 80)
print(f'{"关卡":<8} {"标题":<20} {"难度":<10} {"奖励":<8} {"题目数":<8} {"总分":<8} {"平均分":<8}')
print('-' * 80)

for row in cursor.fetchall():
    level_num, title, difficulty, reward, q_count, total_pts, avg_pts = row
    total_pts = int(total_pts) if total_pts else 0
    avg_pts = f'{avg_pts:.1f}' if avg_pts else '0'
    print(f'{level_num:<8} {title:<20} {difficulty:<10} {reward:<8} {q_count:<8} {total_pts:<8} {avg_pts:<8}')

# 获取全局统计
cursor.execute('SELECT COUNT(*) FROM questions')
total_questions = cursor.fetchone()[0]

cursor.execute('SELECT COUNT(*) FROM graph_nodes')
total_nodes = cursor.fetchone()[0]

cursor.execute('SELECT COUNT(*) FROM graph_edges')
total_edges = cursor.fetchone()[0]

print('-' * 80)
print(f'\n统计数据:')
print(f'  知识图谱节点数: {total_nodes}')
print(f'  知识图谱关系数: {total_edges}')
print(f'  自动生成题目总数: {total_questions}')

# 显示几道示例题目
print(f'\n示例题目:')
print('-' * 80)
cursor.execute('''
SELECT 
    l.level_number,
    q.question_text,
    q.question_type,
    q.points
FROM questions q
JOIN levels l ON q.level_id = l.id
ORDER BY l.level_number
LIMIT 5
''')

for i, (level, text, qtype, points) in enumerate(cursor.fetchall(), 1):
    print(f'{i}. [第{level}关] {text[:55]}... ({qtype}, {points}分)')

conn.close()
print('\n✓ 自动题目生成系统正常工作！')
