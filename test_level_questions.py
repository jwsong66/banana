#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试关卡地图中的自动生成题目
"""
import requests
import json

BASE_URL = "http://127.0.0.1:5000/api"

def test_levels_with_questions():
    """测试获取关卡及其题目"""
    
    print("=" * 80)
    print("测试关卡地图中的自动生成题目")
    print("=" * 80)
    
    # 1. 获取所有关卡
    print("\n【步骤1】获取关卡列表...")
    try:
        response = requests.get(f"{BASE_URL}/levels")
        if response.status_code == 200:
            levels = response.json()
            print(f"✓ 成功获取 {len(levels)} 个关卡")
            
            # 2. 为每个关卡获取详情（含题目）
            print("\n【步骤2】为每个关卡获取题目...")
            for level in levels:
                level_id = level['id']
                try:
                    detail_response = requests.get(f"{BASE_URL}/levels/{level_id}")
                    if detail_response.status_code == 200:
                        level_detail = detail_response.json()
                        questions = level_detail.get('questions', [])
                        print(f"\n  关卡 {level['level_number']}: {level['title']}")
                        print(f"  ├─ ID: {level_id}")
                        print(f"  ├─ 描述: {level.get('description', 'N/A')}")
                        print(f"  ├─ 难度: {level.get('difficulty', 'N/A')}")
                        print(f"  ├─ 奖励: {level.get('reward_coins', 0)} 🍌")
                        print(f"  └─ 题目数: {len(questions)}")
                        
                        # 显示前2道题目
                        for i, q in enumerate(questions[:2], 1):
                            print(f"      ├─ 题目{i} ({q.get('question_type', 'N/A')}): {q.get('question_text', 'N/A')[:50]}...")
                            if q.get('options'):
                                opts = q['options'] if isinstance(q['options'], list) else [q['options']]
                                for opt in opts[:2]:
                                    print(f"      │    • {str(opt)[:40]}")
                        
                        if len(questions) > 2:
                            print(f"      └─ ... 还有 {len(questions) - 2} 道题目")
                    else:
                        print(f"  ✗ 获取关卡{level_id}详情失败: {detail_response.status_code}")
                except Exception as e:
                    print(f"  ✗ 获取关卡{level_id}详情异常: {str(e)}")
        else:
            print(f"✗ 获取关卡列表失败: {response.status_code}")
    except Exception as e:
        print(f"✗ 连接失败: {str(e)}")
        return
    
    # 3. 统计信息
    print("\n" + "=" * 80)
    print("测试总结")
    print("=" * 80)
    
    try:
        # 统计题目总数
        response = requests.get(f"{BASE_URL}/levels")
        if response.status_code == 200:
            levels = response.json()
            total_questions = 0
            question_types = {}
            
            for level in levels:
                detail_response = requests.get(f"{BASE_URL}/levels/{level['id']}")
                if detail_response.status_code == 200:
                    level_detail = detail_response.json()
                    questions = level_detail.get('questions', [])
                    total_questions += len(questions)
                    
                    for q in questions:
                        qtype = q.get('question_type', 'unknown')
                        question_types[qtype] = question_types.get(qtype, 0) + 1
            
            print(f"\n✓ 题目总数: {total_questions}")
            print(f"✓ 题目类型分布:")
            for qtype, count in question_types.items():
                print(f"  • {qtype}: {count}")
            
            if total_questions > 0:
                print("\n✅ 关卡地图中的自动生成题目功能已启用！")
                print("   用户在选择关卡时将自动加载对应的题目。")
            else:
                print("\n⚠️ 未找到任何题目，请确保爬虫已执行。")
    except Exception as e:
        print(f"✗ 统计异常: {str(e)}")

if __name__ == '__main__':
    test_levels_with_questions()
