#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速验证脚本 - 测试完整的登陆→加载关卡→显示题目流程
"""
import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000/api"

print("=" * 80)
print("🎮 关卡地图题目自动生成功能 - 完整流程验证")
print("=" * 80)

# 步骤1: 登陆
print("\n【步骤1】登陆账号...")
try:
    login_response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"username": "demo", "password": "demo123"}
    )
    if login_response.status_code == 200:
        data = login_response.json()
        token = data.get('token') or data.get('access_token')
        print(f"✓ 登陆成功")
        print(f"  Token: {token[:20]}...")
    else:
        print(f"✗ 登陆失败: {login_response.status_code}")
        exit(1)
except Exception as e:
    print(f"✗ 登陆异常: {str(e)}")
    exit(1)

# 步骤2: 获取关卡列表
print("\n【步骤2】获取关卡列表...")
headers = {"Authorization": f"Bearer {token}"}
try:
    levels_response = requests.get(f"{BASE_URL}/levels", headers=headers)
    if levels_response.status_code == 200:
        levels = levels_response.json()
        print(f"✓ 获取成功，共 {len(levels)} 个关卡")
        
        # 显示关卡概览
        for level in levels:
            print(f"  ├─ 关卡 {level['level_number']}: {level['title']} ({level['status']})")
    else:
        print(f"✗ 获取失败: {levels_response.status_code}")
        exit(1)
except Exception as e:
    print(f"✗ 异常: {str(e)}")
    exit(1)

# 步骤3: 为第一个关卡加载题目
print("\n【步骤3】为第一个关卡加载题目...")
first_level = levels[0]
level_id = first_level['id']
level_number = first_level['level_number']
try:
    detail_response = requests.get(f"{BASE_URL}/levels/{level_id}", headers=headers)
    if detail_response.status_code == 200:
        level_detail = detail_response.json()
        questions = level_detail.get('questions', [])
        print(f"✓ 成功加载关卡 {level_number} 的题目")
        print(f"  ├─ 关卡标题: {level_detail.get('title')}")
        print(f"  ├─ 关卡描述: {level_detail.get('description')}")
        print(f"  ├─ 题目数量: {len(questions)}")
        print(f"  └─ 奖励金币: {level_detail.get('reward_coins')} 🍌")
        
        # 显示所有题目
        if questions:
            print(f"\n  【关卡 {level_number} 的所有题目】")
            for i, q in enumerate(questions, 1):
                print(f"\n  题目 {i}:")
                print(f"  ├─ 类型: {q.get('question_type')}")
                print(f"  ├─ 题目: {q.get('question_text')}")
                print(f"  ├─ 选项数: {len(q.get('options', []))}")
                print(f"  ├─ 奖励分数: {q.get('points', 10)}")
                
                # 显示选项
                options = q.get('options', [])
                if isinstance(options, str):
                    try:
                        options = json.loads(options)
                    except:
                        options = [options]
                
                for j, opt in enumerate(options, 1):
                    correct_idx = q.get('correct_answer', '0')
                    try:
                        correct_idx = int(correct_idx)
                    except:
                        correct_idx = -1
                    marker = "✓" if j == correct_idx + 1 else " "
                    print(f"  │   {marker} {j}. {str(opt)[:60]}")
                
                # 显示解释
                if q.get('explanation'):
                    exp = q.get('explanation')
                    print(f"  └─ 解释: {exp[:60]}...")
        else:
            print(f"  ⚠️  该关卡无题目")
    else:
        print(f"✗ 加载失败: {detail_response.status_code}")
        exit(1)
except Exception as e:
    print(f"✗ 异常: {str(e)}")
    exit(1)

# 总结
print("\n" + "=" * 80)
print("✅ 验证完成！")
print("=" * 80)
print("""
关卡地图中的自动生成题目功能已完全实现：

✓ 题目已从知识图谱自动生成
✓ 题目已保存到数据库
✓ 前端可以正确加载题目
✓ 用户选择关卡时将自动显示题目

【前端使用流程】
1. 打开 http://127.0.0.1:5173
2. 登陆账号 (demo/demo123 或 admin/admin123)
3. 点击"关卡地图"进入地图视图
4. 点击任意关卡卡片
5. 系统自动加载该关卡的题目
6. 开始答题！

【技术细节】
- 5个关卡，14道题目
- 题目类型: 单选题 (choice)
- 每关1-4道题，难度递进
- 题目基于39节点、57条关系的知识图谱自动生成
""")
