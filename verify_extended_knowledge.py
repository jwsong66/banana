#!/usr/bin/env python3
"""验证扩展后的知识图谱和题目"""

import sqlite3
import json

db_path = 'backend/banana_adventure.db'
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row

print("=" * 80)
print("扩展知识图谱验证报告")
print("=" * 80)

# 1. 节点统计
print("\n【知识图谱节点统计】")
cursor = conn.cursor()
cursor.execute('SELECT type, COUNT(*) as count FROM graph_nodes GROUP BY type ORDER BY count DESC')
node_types = cursor.fetchall()

total_nodes = 0
for row in node_types:
    print(f"  {row['type']:25s}: {row['count']:3d} 个")
    total_nodes += row['count']

print(f"\n  总节点数: {total_nodes}")

# 2. 关系统计
cursor.execute('SELECT COUNT(*) as count FROM graph_edges')
edge_count = cursor.fetchone()['count']
print(f"  总关系数: {edge_count}")

# 3. 物种详情
print("\n【物种详细信息】")
cursor.execute('SELECT * FROM graph_nodes WHERE type = "species" ORDER BY id')
species = cursor.fetchall()

for sp in species:
    props = json.loads(sp['properties'])
    print(f"\n  {sp['label']:15s}")
    print(f"    学名: {props.get('scientific_name', '未知')}")
    print(f"    保护等级: {props.get('status', '未知')}")
    print(f"    种群数量: {props.get('population', '未知')}")
    print(f"    分布: {props.get('distribution', '未知')}")

# 4. 地区分布
print("\n【地理分布】")
cursor.execute('SELECT * FROM graph_nodes WHERE type = "region" ORDER BY id')
regions = cursor.fetchall()

for region in regions:
    props = json.loads(region['properties'])
    species_count = props.get('灵长类物种数', 0)
    print(f"  {region['label']:10s}: {species_count} 个物种")

# 5. 栖息地类型
print("\n【栖息地类型】")
cursor.execute('SELECT * FROM graph_nodes WHERE type = "habitat" ORDER BY id')
habitats = cursor.fetchall()

for habitat in habitats:
    props = json.loads(habitat['properties'])
    altitude = props.get('altitude', '未知')
    print(f"  {habitat['label']:20s}: 海拔 {altitude}")

# 6. 威胁因素
print("\n【威胁因素】")
cursor.execute('SELECT * FROM graph_nodes WHERE type = "threat" ORDER BY id')
threats = cursor.fetchall()

for threat in threats:
    props = json.loads(threat['properties'])
    severity = props.get('severity', '未知')
    print(f"  {threat['label']:15s}: 严重程度 {severity}")

# 7. 保护措施
print("\n【保护措施】")
cursor.execute('SELECT * FROM graph_nodes WHERE type = "conservation_action" ORDER BY id')
actions = cursor.fetchall()

for action in actions:
    print(f"  • {action['label']}")

# 8. 题目统计
print("\n【关卡与题目】")
cursor.execute('''
    SELECT l.level_number, l.title, l.difficulty, COUNT(q.id) as question_count
    FROM levels l
    LEFT JOIN questions q ON l.id = q.level_id
    GROUP BY l.id
    ORDER BY l.level_number
''')
levels = cursor.fetchall()

for level in levels:
    print(f"\n  关卡 {level['level_number']}: {level['title']}")
    print(f"    难度: {level['difficulty']}")
    print(f"    题目数: {level['question_count']}")

# 9. 题目样例
print("\n【题目样例】(每关1道)")
for level_num in range(1, 6):
    cursor.execute('''
        SELECT q.*, l.title as level_title
        FROM questions q
        JOIN levels l ON q.level_id = l.id
        WHERE l.level_number = ?
        LIMIT 1
    ''', (level_num,))
    
    question = cursor.fetchone()
    if question:
        options = json.loads(question['options']) if question['options'] else []
        print(f"\n  【关卡{level_num}: {question['level_title']}】")
        print(f"  题目: {question['question_text']}")
        print(f"  类型: {question['question_type']}")
        print(f"  选项:")
        for i, opt in enumerate(options):
            marker = "✓" if opt == question['correct_answer'] else " "
            print(f"    {chr(65+i)}. [{marker}] {opt}")
        print(f"  分值: {question['points']} 分")
        print(f"  解析: {question['explanation']}")

# 10. 新增内容统计
print("\n【新增内容统计】")
cursor.execute('SELECT COUNT(*) FROM graph_nodes WHERE type = "adaptation"')
adaptation_count = cursor.fetchone()[0]
print(f"  适应性特征: {adaptation_count} 个")

cursor.execute('SELECT COUNT(*) FROM graph_nodes WHERE type = "communication"')
comm_count = cursor.fetchone()[0]
print(f"  交流方式: {comm_count} 个")

cursor.execute('SELECT COUNT(*) FROM graph_nodes WHERE type = "value"')
value_count = cursor.fetchone()[0]
print(f"  价值类型: {value_count} 个")

print("\n" + "=" * 80)
print("验证完成!")
print("=" * 80)

conn.close()
