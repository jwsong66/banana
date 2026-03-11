#!/usr/bin/env python3
import requests
import sys

BASE = 'http://127.0.0.1:5000/api/game'

def test_level_4_loaded():
    print('测试: /api/game/levels/4 返回我们的 level_4.json 内容')
    try:
        r = requests.get(f'{BASE}/levels/4')
    except Exception as e:
        print('✗ 请求失败:', e)
        sys.exit(2)

    if r.status_code != 200:
        print('✗ 接口返回状态:', r.status_code)
        sys.exit(2)

    data = r.json()
    title = data.get('title', '')
    questions = data.get('questions', [])

    print('关卡标题:', title)
    print('题目数量:', len(questions))

    if title != '生态习性与威胁':
        print('✗ 关卡标题不匹配 (期望: 生态习性与威胁)')
        sys.exit(2)

    if len(questions) != 3:
        print(f'✗ 题目数量不正确: 期望 3，实际 {len(questions)}')
        sys.exit(2)

    # 简单校验每道题的字段
    required = ['id', 'type', 'question_text', 'correct_answer']
    for q in questions:
        for f in required:
            if f not in q:
                print(f"✗ 题目缺少字段 {f}: {q}")
                sys.exit(2)

    print('✓ 测试通过：level_4 已正确加载并通过 API 可用')

if __name__ == '__main__':
    test_level_4_loaded()
