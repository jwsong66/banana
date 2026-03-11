#!/usr/bin/env python3
"""
测试关卡加载流程
"""
import requests
import json

BASE_URL = "http://127.0.0.1:5000/api"

def test_login():
    """测试登录"""
    print("\n=== 测试登录 ===")
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "username": "demo",
        "password": "demo123"
    })
    print(f"状态码: {response.status_code}")
    data = response.json()
    print(f"响应: {json.dumps(data, indent=2, ensure_ascii=False)}")
    
    if response.status_code == 200:
        token = data.get('token')
        print(f"\n获取到 Token: {token[:50]}...")
        return token
    return None

def test_get_levels(token):
    """测试获取关卡列表"""
    print("\n=== 测试获取关卡列表 ===")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/levels", headers=headers)
    print(f"状态码: {response.status_code}")
    data = response.json()
    print(f"关卡数量: {len(data)}")
    if data:
        print(f"第一个关卡: {json.dumps(data[0], indent=2, ensure_ascii=False)}")
    return data

def test_get_level_detail(token, level_id):
    """测试获取关卡详情"""
    print(f"\n=== 测试获取关卡 {level_id} 详情 ===")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/levels/{level_id}", headers=headers)
    print(f"状态码: {response.status_code}")
    data = response.json()
    print(f"关卡: {data.get('title')}")
    print(f"题目数: {len(data.get('questions', []))}")
    if data.get('questions'):
        print(f"第一个题目: {json.dumps(data['questions'][0], indent=2, ensure_ascii=False)}")
    return data

if __name__ == "__main__":
    # 测试登录
    token = test_login()
    
    if token:
        # 测试获取关卡列表
        levels = test_get_levels(token)
        
        # 测试获取第一个关卡的详情
        if levels:
            level_detail = test_get_level_detail(token, levels[0]['id'])
            
            print("\n=== 总结 ===")
            print(f"✓ 登录成功")
            print(f"✓ 获取关卡列表成功 ({len(levels)} 个关卡)")
            print(f"✓ 获取关卡详情成功 (包含 {len(level_detail.get('questions', []))} 个题目)")
    else:
        print("❌ 登录失败")
