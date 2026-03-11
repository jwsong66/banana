#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试新题型是否能正确加载"""

import sqlite3
import json

# 连接数据库
conn = sqlite3.connect('banana_adventure.db')
cursor = conn.cursor()

# 查询所有题目
cursor.execute('SELECT id, level_id, question_type, question_text, points FROM questions')
questions = cursor.fetchall()

print("=" * 70)
print("题目多样性测试报告")
print("=" * 70)

# 按题型统计
question_types = {}
for q_id, level_id, q_type, q_text, points in questions:
    if q_type not in question_types:
        question_types[q_type] = []
    question_types[q_type].append({
        'id': q_id,
        'level_id': level_id,
        'text': q_text[:50] + '...' if len(q_text) > 50 else q_text,
        'points': points
    })

print(f"\n✓ 总题目数: {len(questions)}")
print(f"✓ 题型种类: {len(question_types)}")
print("\n题型分布:")
for q_type in sorted(question_types.keys()):
    count = len(question_types[q_type])
    percentage = (count / len(questions)) * 100
    print(f"  - {q_type:20s}: {count:2d} 题 ({percentage:5.1f}%)")

print("\n各关卡题型分布:")
for level_id in range(1, 6):
    level_questions = [q for q in questions if q[1] == level_id]
    if level_questions:
        types = {}
        for q in level_questions:
            q_type = q[2]
            types[q_type] = types.get(q_type, 0) + 1
        type_str = ', '.join([f"{t}({n})" for t, n in sorted(types.items())])
        print(f"  第 {level_id} 关: {len(level_questions):2d} 题 - {type_str}")

print("\n题型样本展示:")
for q_type in sorted(question_types.keys()):
    sample = question_types[q_type][0]
    print(f"\n【{q_type}】")
    print(f"  ID: {sample['id']}")
    print(f"  文本: {sample['text']}")
    print(f"  分值: {sample['points']}")

# 检查新题型的详细字段
print("\n\n新题型详细数据检查:")
print("=" * 70)

for q_type in ['true_false', 'fill_blank', 'multiple_choice', 'matching', 'ordering']:
    cursor.execute(f"SELECT id, question_text, options, correct_answer FROM questions WHERE question_type = '{q_type}' LIMIT 1")
    result = cursor.fetchone()
    if result:
        q_id, q_text, options_raw, correct_raw = result
        print(f"\n【{q_type}】(ID: {q_id})")
        print(f"题目: {q_text[:60]}")
        try:
            options = json.loads(options_raw) if options_raw else None
            correct = json.loads(correct_raw) if correct_raw else correct_raw
            print(f"选项: {options}")
            print(f"答案: {correct}")
        except:
            print(f"选项: {options_raw[:50]}")
            print(f"答案: {correct_raw[:50]}")

conn.close()
print("\n✓ 测试完成！")
