#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试 API 返回格式"""

import requests
import json

# 基础 URL
BASE_URL = "http://127.0.0.1:5000/api"

# 获取所有关卡
print("=" * 70)
print("获取关卡列表...")
print("=" * 70)

response = requests.get(f"{BASE_URL}/levels")
levels = response.json()

print(f"\n✓ 获取到 {len(levels)} 个关卡")

# 获取第一个关卡的详情
if levels:
    level_id = levels[0]['id']
    print(f"\n获取关卡 {level_id} 的详情...")
    
    response = requests.get(f"{BASE_URL}/levels/{level_id}")
    level_detail = response.json()
    
    questions = level_detail.get('questions', [])
    print(f"\n✓ 获取到 {len(questions)} 道题目")
    
    # 显示不同题型的样本
    print("\n题型样本展示:")
    print("=" * 70)
    
    seen_types = set()
    for q in questions:
        q_type = q.get('question_type', 'unknown')
        
        if q_type not in seen_types:
            seen_types.add(q_type)
            print(f"\n【{q_type}】")
            print(f"题目: {q.get('question_text', '')[:60]}")
            print(f"分值: {q.get('points', 0)}")
            
            # 显示对应的字段
            if q_type == 'choice':
                print(f"选项: {q.get('options', [])}")
                print(f"答案: {q.get('correct_answer', '')}")
            elif q_type == 'true_false':
                print(f"答案: {q.get('correct_answer', '')}")
            elif q_type == 'fill_blank':
                print(f"提示: {q.get('blank', '')}")
                print(f"答案: {q.get('correct_answer', '')}")
            elif q_type == 'multiple_choice':
                print(f"选项: {q.get('options', [])}")
                print(f"答案: {q.get('correct_answer', [])}")
            elif q_type == 'matching':
                print(f"配对: {q.get('pairs', [])}")
                print(f"答案: {q.get('correct_answer', {})}")
            elif q_type == 'ordering':
                print(f"项目: {q.get('items', [])}")
                print(f"答案: {q.get('correct_answer', [])}")

print("\n\n✓ API 格式测试完成！")
