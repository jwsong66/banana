#!/usr/bin/env python3
"""测试扩展后的API和题目"""

import requests
import json

BASE_URL = "http://127.0.0.1:5000"

print("=" * 80)
print("扩展知识图谱API测试")
print("=" * 80)

# 1. 测试登录
print("\n【1. 测试登录】")
login_data = {"username": "admin", "password": "admin123"}
try:
    response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
    if response.status_code == 200:
        data = response.json()
        token = data.get('access_token') or data.get('token')
        if token:
            print(f"✓ 登录成功, Token: {token[:30]}...")
            headers = {"Authorization": f"Bearer {token}"}
        else:
            print(f"✗ 未获取到Token: {data}")
            headers = {}
    else:
        print(f"✗ 登录失败: {response.status_code} - {response.text}")
        headers = {}
except Exception as e:
    print(f"✗ 登录异常: {e}")
    headers = {}

# 2. 获取关卡列表
print("\n【2. 获取关卡列表】")
response = requests.get(f"{BASE_URL}/api/levels", headers=headers)
if response.status_code == 200:
    levels = response.json()
    print(f"✓ 获取到 {len(levels)} 个关卡:")
    for level in levels:
        print(f"  - 关卡{level['level_number']}: {level['title']} ({level['difficulty']})")
else:
    print(f"✗ 获取关卡失败: {response.status_code}")

# 3. 测试每个关卡的题目
print("\n【3. 测试各关卡题目】")
for level_num in range(1, 6):
    # 找到对应的关卡ID
    level_data = next((l for l in levels if l['level_number'] == level_num), None)
    if not level_data:
        continue
    
    level_id = level_data['id']
    response = requests.get(f"{BASE_URL}/api/levels/{level_id}", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        questions = data.get('questions', [])
        print(f"\n  【关卡{level_num}: {level_data['title']}】")
        print(f"  题目数: {len(questions)}")
        
        # 显示第一道题
        if questions:
            q = questions[0]
            print(f"\n  示例题目:")
            print(f"  Q: {q['question_text']}")
            print(f"  类型: {q['question_type']}")
            
            if q.get('options'):
                try:
                    options = json.loads(q['options']) if isinstance(q['options'], str) else q['options']
                    print(f"  选项:")
                    for i, opt in enumerate(options):
                        marker = "✓" if opt == q['correct_answer'] else " "
                        print(f"    {chr(65+i)}. [{marker}] {opt}")
                except:
                    print(f"  选项: {q.get('options')}")
            
            print(f"  分值: {q.get('points', 10)} 分")
    else:
        print(f"  ✗ 获取关卡{level_num}题目失败: {response.status_code}")

# 4. 测试知识图谱API
print("\n【4. 测试知识图谱API】")
response = requests.get(f"{BASE_URL}/api/knowledge/graph", headers=headers)
if response.status_code == 200:
    graph_data = response.json()
    nodes = graph_data.get('nodes', [])
    edges = graph_data.get('edges', [])
    print(f"✓ 知识图谱加载成功:")
    print(f"  - 节点数: {len(nodes)}")
    print(f"  - 关系数: {len(edges)}")
    
    # 统计节点类型
    from collections import Counter
    type_counts = Counter(node['type'] for node in nodes)
    print(f"\n  节点类型分布:")
    for node_type, count in sorted(type_counts.items(), key=lambda x: -x[1])[:10]:
        print(f"    {node_type:20s}: {count:2d} 个")
else:
    print(f"✗ 知识图谱加载失败: {response.status_code}")

# 5. 测试搜索功能
print("\n【5. 测试知识点搜索】")
search_terms = ["滇金丝猴", "云南", "栖息地丧失", "自然保护区"]
for term in search_terms:
    response = requests.get(f"{BASE_URL}/api/knowledge/search?q={term}", headers=headers)
    if response.status_code == 200:
        results = response.json()
        print(f"  '{term}' - 找到 {len(results)} 个结果")
    else:
        print(f"  '{term}' - 搜索失败: {response.status_code}")

print("\n" + "=" * 80)
print("测试完成!")
print("=" * 80)
