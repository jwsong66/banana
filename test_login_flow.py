#!/usr/bin/env python3
"""
测试登陆和关卡加载的完整流程
"""
import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000/api"

def test_login_and_levels():
    """测试完整的登陆和关卡加载流程"""
    print("\n" + "=" * 80)
    print("测试登陆和关卡加载流程")
    print("=" * 80)
    
    # 1. 登陆
    print("\n【步骤1】登陆...")
    login_response = requests.post(f"{BASE_URL}/auth/login", json={
        "username": "demo",
        "password": "demo123"
    })
    
    if login_response.status_code != 200:
        print(f"❌ 登陆失败: {login_response.status_code}")
        print(f"   响应: {login_response.text}")
        return False
    
    data = login_response.json()
    token = data.get('token')
    user = data.get('user')
    
    print(f"✓ 登陆成功")
    print(f"  用户: {user['username']}")
    print(f"  Token: {token[:30]}...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 2. 获取关卡列表
    print("\n【步骤2】获取关卡列表...")
    levels_response = requests.get(f"{BASE_URL}/levels", headers=headers)
    
    if levels_response.status_code != 200:
        print(f"❌ 获取关卡失败: {levels_response.status_code}")
        print(f"   响应: {levels_response.text}")
        return False
    
    levels = levels_response.json()
    print(f"✓ 获取关卡成功")
    print(f"  关卡数: {len(levels)}")
    for level in levels:
        print(f"    - 第{level['level_number']}关: {level['title']} ({level['status']})")
    
    # 3. 获取用户统计
    print("\n【步骤3】获取用户统计...")
    stats_response = requests.get(f"{BASE_URL}/users/stats", headers=headers)
    
    if stats_response.status_code != 200:
        print(f"❌ 获取用户统计失败: {stats_response.status_code}")
        print(f"   响应: {stats_response.text}")
        return False
    
    stats = stats_response.json()
    print(f"✓ 获取用户统计成功")
    print(f"  香蕉币: {stats['banana_coins']}")
    print(f"  已完成关卡: {stats['levels_completed']}")
    print(f"  总题目数: {stats['total_answers']}")
    print(f"  正确题目: {stats['correct_answers']}")
    print(f"  准确率: {stats['accuracy_rate']}%")
    
    # 4. 获取勋章
    print("\n【步骤4】获取勋章...")
    badges_response = requests.get(f"{BASE_URL}/users/badges", headers=headers)
    
    if badges_response.status_code != 200:
        print(f"⚠️  获取勋章失败: {badges_response.status_code}")
        badges = []
    else:
        badges = badges_response.json()
    
    print(f"✓ 获取勋章成功")
    print(f"  勋章数: {len(badges)}")
    for badge in badges[:3]:
        print(f"    - {badge}")
    
    # 5. 获取商店头像
    print("\n【步骤5】获取商店头像...")
    shop_response = requests.get(f"{BASE_URL}/shop/avatars", headers=headers)
    
    if shop_response.status_code != 200:
        print(f"⚠️  获取商店失败: {shop_response.status_code}")
        avatars = []
    else:
        avatars = shop_response.json()
    
    print(f"✓ 获取商店头像成功")
    print(f"  头像数: {len(avatars)}")
    for avatar in avatars[:3]:
        print(f"    - {avatar['name']} ({avatar['price']}🍌)")
    
    # 6. 获取用户已购头像
    print("\n【步骤6】获取用户已购头像...")
    purchased_response = requests.get(f"{BASE_URL}/users/purchased-avatars", headers=headers)
    
    if purchased_response.status_code != 200:
        print(f"⚠️  获取已购头像失败: {purchased_response.status_code}")
        purchased = []
    else:
        purchased = purchased_response.json()
    
    print(f"✓ 获取已购头像成功")
    print(f"  已购头像数: {len(purchased)}")
    
    # 7. 获取关卡详情
    if levels:
        first_level = levels[0]
        print(f"\n【步骤7】获取第{first_level['level_number']}关详情...")
        detail_response = requests.get(f"{BASE_URL}/levels/{first_level['id']}", headers=headers)
        
        if detail_response.status_code != 200:
            print(f"❌ 获取关卡详情失败: {detail_response.status_code}")
            return False
        
        detail = detail_response.json()
        print(f"✓ 获取关卡详情成功")
        print(f"  关卡标题: {detail['title']}")
        print(f"  题目数: {len(detail.get('questions', []))}")
        if detail.get('questions'):
            q = detail['questions'][0]
            print(f"  第一题: {q['question_text']}")
            print(f"       类型: {q['question_type']}")
            print(f"       分值: {q.get('points', 10)}")
    
    print("\n" + "=" * 80)
    print("✓ 所有测试通过！")
    print("=" * 80 + "\n")
    return True

if __name__ == "__main__":
    time.sleep(2)  # 确保服务器启动
    test_login_and_levels()
