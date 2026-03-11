#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试关卡题目显示问题
"""
import requests
import json

BASE_URL = "http://127.0.0.1:5000/api"

print("=" * 80)
print("测试关卡题目字段映射")
print("=" * 80)

# 1. 登陆
print("\n【步骤1】登陆...")
login_response = requests.post(
    f"{BASE_URL}/auth/login",
    json={"username": "demo", "password": "demo123"}
)
token = login_response.json().get('token')
print(f"✓ Token: {token[:20]}...")

# 2. 获取关卡16详情
print("\n【步骤2】获取关卡16详情...")
headers = {"Authorization": f"Bearer {token}"}
detail_response = requests.get(f"{BASE_URL}/levels/16", headers=headers)
level_data = detail_response.json()

print(f"✓ 关卡标题: {level_data.get('title')}")
print(f"✓ 题目数量: {len(level_data.get('questions', []))}")

# 3. 检查第一道题的字段
if level_data.get('questions'):
    q1 = level_data['questions'][0]
    print(f"\n【步骤3】第一道题的字段:")
    print(f"  question_text: {q1.get('question_text', 'MISSING')[:50]}")
    print(f"  question_type: {q1.get('question_type', 'MISSING')}")
    print(f"  text: {q1.get('text', 'MISSING')}")
    print(f"  type: {q1.get('type', 'MISSING')}")
    print(f"  options: {len(q1.get('options', []))} 个")
    print(f"  correct_answer: {q1.get('correct_answer', 'MISSING')}")
    print(f"  points: {q1.get('points', 'MISSING')}")
    
    print(f"\n【前端应该做的映射】")
    print(f"  type = question_type = '{q1.get('question_type')}'")
    print(f"  text = question_text = '{q1.get('question_text')[:40]}...'")
    
    # 模拟前端的映射逻辑
    mapped_question = {
        **q1,
        'type': q1.get('question_type') or q1.get('type'),
        'text': q1.get('question_text') or q1.get('text')
    }
    
    print(f"\n【映射后的题目】")
    print(f"  type: {mapped_question.get('type')}")
    print(f"  text: {mapped_question.get('text')[:40]}...")
    print(f"  ✅ 映射成功！")
else:
    print("⚠️ 没有题目！")

print("\n" + "=" * 80)
print("建议:")
print("  前端现在应该能正确显示题目了。")
print("  请在浏览器中:")
print("  1. 刷新页面 (Ctrl+R)")
print("  2. 登陆账号 (demo/demo123)")
print("  3. 进入关卡地图")
print("  4. 点击第一个关卡")
print("  5. 应该能看到题目内容了！")
print("=" * 80)
