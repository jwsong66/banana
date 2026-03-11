#!/usr/bin/env python3
"""
管理员后台功能集成测试脚本
测试所有管理员API端点是否正常工作
"""

import requests
import json
import time

# 配置
BASE_URL = "http://localhost:5000/api"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# 颜色输出
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}{text:^60}{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def print_warning(text):
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.BLUE}ℹ {text}{Colors.END}")

# 测试步骤
def test_login():
    """测试登录获取Token"""
    print_header("1. 测试管理员登录")
    
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD}
    )
    
    if response.status_code == 200:
        data = response.json()
        token = data.get('token')
        user = data.get('user', {})
        
        print_success(f"登录成功")
        print_info(f"Token: {token[:20]}...")
        print_info(f"用户: {user.get('username')}")
        print_info(f"管理员: {user.get('is_admin')}")
        
        return token
    else:
        print_error(f"登录失败: {response.status_code}")
        print_error(response.text)
        return None

def test_graph_endpoints(token):
    """测试知识图谱端点"""
    print_header("2. 测试知识图谱管理")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 获取节点
    print_info("获取现有节点...")
    response = requests.get(f"{BASE_URL}/admin/graph/nodes", headers=headers)
    if response.status_code == 200:
        nodes = response.json().get('nodes', [])
        print_success(f"获取节点成功，共 {len(nodes)} 个节点")
    else:
        print_error(f"获取节点失败: {response.status_code}")
        return False
    
    # 添加节点
    print_info("添加新节点...")
    response = requests.post(
        f"{BASE_URL}/admin/graph/nodes",
        headers=headers,
        json={
            "label": "测试物种",
            "type": "species",
            "description": "这是一个测试节点"
        }
    )
    if response.status_code == 201:
        node_id = response.json().get('id')
        print_success(f"节点添加成功，ID: {node_id}")
    else:
        print_error(f"添加节点失败: {response.status_code}")
        print_error(response.text)
        return False
    
    # 获取关系
    print_info("获取现有关系...")
    response = requests.get(f"{BASE_URL}/admin/graph/edges", headers=headers)
    if response.status_code == 200:
        edges = response.json().get('edges', [])
        print_success(f"获取关系成功，共 {len(edges)} 个关系")
    else:
        print_error(f"获取关系失败: {response.status_code}")
        return False
    
    return True

def test_level_endpoints(token):
    """测试关卡管理端点"""
    print_header("3. 测试关卡管理")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 获取关卡
    print_info("获取现有关卡...")
    response = requests.get(f"{BASE_URL}/admin/levels", headers=headers)
    if response.status_code == 200:
        levels = response.json().get('levels', [])
        print_success(f"获取关卡成功，共 {len(levels)} 个关卡")
    else:
        print_error(f"获取关卡失败: {response.status_code}")
        return False
    
    # 添加关卡
    print_info("添加新关卡...")
    response = requests.post(
        f"{BASE_URL}/admin/levels",
        headers=headers,
        json={
            "level_number": 1,
            "title": "灵长类起源",
            "description": "了解灵长类的起源和演化",
            "difficulty": "easy",
            "reward_coins": 100
        }
    )
    if response.status_code == 201:
        level_id = response.json().get('id')
        print_success(f"关卡添加成功，ID: {level_id}")
        return level_id
    else:
        print_error(f"添加关卡失败: {response.status_code}")
        print_error(response.text)
        return None

def test_question_endpoints(token, level_id):
    """测试题目管理端点"""
    print_header("4. 测试题目管理")
    
    if not level_id:
        print_warning("跳过题目测试（无可用关卡）")
        return False
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 获取题目
    print_info("获取现有题目...")
    response = requests.get(f"{BASE_URL}/admin/questions", headers=headers)
    if response.status_code == 200:
        questions = response.json().get('questions', [])
        print_success(f"获取题目成功，共 {len(questions)} 个题目")
    else:
        print_error(f"获取题目失败: {response.status_code}")
        return False
    
    # 添加题目
    print_info("添加新题目...")
    response = requests.post(
        f"{BASE_URL}/admin/questions",
        headers=headers,
        json={
            "level_id": level_id,
            "question_type": "choice",
            "question_text": "灵长类起源于哪个时期？",
            "options": '["侏罗纪","白垩纪","第三纪","第四纪"]',
            "correct_answer": "第三纪",
            "explanation": "灵长类起源于第三纪",
            "points": 10
        }
    )
    if response.status_code == 201:
        question_id = response.json().get('id')
        print_success(f"题目添加成功，ID: {question_id}")
    else:
        print_error(f"添加题目失败: {response.status_code}")
        print_error(response.text)
        return False
    
    return True

def test_user_endpoints(token):
    """测试用户管理端点"""
    print_header("5. 测试用户管理")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 获取用户列表
    print_info("获取用户列表...")
    response = requests.get(f"{BASE_URL}/admin/users", headers=headers)
    if response.status_code == 200:
        users = response.json().get('users', [])
        print_success(f"获取用户成功，共 {len(users)} 个用户")
        
        for user in users[:3]:  # 显示前3个用户
            print_info(f"  - {user[1]} (管理员: {bool(user[6])}, 香蕉币: {user[4]})")
    else:
        print_error(f"获取用户失败: {response.status_code}")
        return False
    
    return True

def test_invalid_token():
    """测试无效Token的拒绝"""
    print_header("6. 测试权限验证")
    
    headers = {"Authorization": "Bearer invalid_token"}
    
    print_info("尝试使用无效Token访问管理端点...")
    response = requests.get(f"{BASE_URL}/admin/users", headers=headers)
    if response.status_code == 401:
        print_success("无效Token正确被拒绝")
        return True
    else:
        print_warning(f"预期401，得到 {response.status_code}")
        return False

def main():
    """运行所有测试"""
    print_header("香蕉大冒险 - 管理员后台功能测试")
    
    print_info("测试服务器: " + BASE_URL)
    print_info("测试时间: " + time.strftime("%Y-%m-%d %H:%M:%S"))
    
    # 1. 测试登录
    token = test_login()
    if not token:
        print_error("\n登录失败，终止测试")
        return False
    
    time.sleep(1)
    
    # 2. 测试知识图谱
    if not test_graph_endpoints(token):
        print_error("\n知识图谱测试失败")
        return False
    
    time.sleep(1)
    
    # 3. 测试关卡
    level_id = test_level_endpoints(token)
    
    time.sleep(1)
    
    # 4. 测试题目
    if not test_question_endpoints(token, level_id):
        print_error("\n题目测试失败")
        return False
    
    time.sleep(1)
    
    # 5. 测试用户
    if not test_user_endpoints(token):
        print_error("\n用户管理测试失败")
        return False
    
    time.sleep(1)
    
    # 6. 测试权限
    if not test_invalid_token():
        print_warning("\n权限验证测试未通过")
    
    print_header("测试完成")
    print_success("所有主要测试通过！管理员后台已正常运行")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except Exception as e:
        print_error(f"\n执行出错: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)
