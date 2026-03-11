import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_auth_flow():
    """测试认证流程"""
    print("🔐 测试用户认证系统")
    print("=" * 50)
    
    # 1. 注册新用户
    print("1. 测试用户注册...")
    register_data = {
        "username": "test_user",
        "email": "test@example.com",
        "password": "test123",
        "nickname": "测试用户"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
    print(f"   注册响应: {response.status_code}")
    if response.status_code == 201:
        print("   ✅ 注册成功")
        token = response.json()["token"]
    else:
        print(f"   ❌ 注册失败: {response.text}")
        return
    
    # 2. 使用新用户登录
    print("\n2. 测试用户登录...")
    login_data = {
        "username": "test_user",
        "password": "test123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print(f"   登录响应: {response.status_code}")
    if response.status_code == 200:
        print("   ✅ 登录成功")
        token = response.json()["token"]
        user_data = response.json()["user"]
        print(f"   用户信息: {json.dumps(user_data, indent=2, ensure_ascii=False)}")
    else:
        print(f"   ❌ 登录失败: {response.text}")
        return
    
    # 3. 获取用户信息
    print("\n3. 测试获取用户信息...")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/users/profile", headers=headers)
    print(f"   获取信息响应: {response.status_code}")
    if response.status_code == 200:
        print("   ✅ 获取用户信息成功")
        profile = response.json()["user"]
        print(f"   用户昵称: {profile['nickname']}")
        print(f"   香蕉币: {profile['banana_coins']}")
    else:
        print(f"   ❌ 获取信息失败: {response.text}")
    
    # 4. 更新用户信息
    print("\n4. 测试更新用户信息...")
    update_data = {
        "nickname": "香蕉探险家",
        "bio": "我正在探索灵长类动物的奇妙世界！"
    }
    
    response = requests.put(f"{BASE_URL}/users/profile", 
                           json=update_data, 
                           headers=headers)
    print(f"   更新信息响应: {response.status_code}")
    if response.status_code == 200:
        print("   ✅ 更新用户信息成功")
        updated_profile = response.json()["user"]
        print(f"   新昵称: {updated_profile['nickname']}")
        print(f"   个人简介: {updated_profile['bio']}")
    else:
        print(f"   ❌ 更新信息失败: {response.text}")
    
    # 5. 获取用户统计
    print("\n5. 测试获取用户统计...")
    response = requests.get(f"{BASE_URL}/users/stats", headers=headers)
    print(f"   获取统计响应: {response.status_code}")
    if response.status_code == 200:
        print("   ✅ 获取统计信息成功")
        stats = response.json()["stats"]
        print(f"   统计数据: {json.dumps(stats, indent=2, ensure_ascii=False)}")
    else:
        print(f"   ❌ 获取统计失败: {response.text}")
    
    print("\n" + "=" * 50)
    print("✅ 认证系统测试完成！")

def test_default_accounts():
    """测试默认账号"""
    print("\n🔑 测试默认账号")
    print("=" * 50)
    
    # 测试管理员账号
    print("1. 测试管理员账号登录...")
    admin_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=admin_data)
    if response.status_code == 200:
        print("   ✅ 管理员登录成功")
        admin_info = response.json()["user"]
        print(f"   管理员昵称: {admin_info['nickname']}")
        print(f"   管理员香蕉币: {admin_info['banana_coins']}")
    else:
        print(f"   ❌ 管理员登录失败: {response.text}")
    
    # 测试演示账号
    print("\n2. 测试演示账号登录...")
    demo_data = {
        "username": "demo",
        "password": "demo123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=demo_data)
    if response.status_code == 200:
        print("   ✅ 演示账号登录成功")
        demo_info = response.json()["user"]
        print(f"   演示账号昵称: {demo_info['nickname']}")
    else:
        print(f"   ❌ 演示账号登录失败: {response.text}")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    # 先确保服务器在运行
    print("确保后端服务器正在运行 (http://localhost:5000)")
    
    try:
        # 测试默认账号
        test_default_accounts()
        
        # 测试完整认证流程
        test_auth_flow()
        
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请先启动后端服务器")
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")