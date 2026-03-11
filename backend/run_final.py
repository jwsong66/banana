"""
香蕉大冒险后端 - 最终保证版
所有路由都在这一个文件里，保证能运行
"""
from flask import Flask, jsonify, request
import time
import json
import uuid
from werkzeug.security import generate_password_hash

app = Flask(__name__)

# ============ 模拟数据存储 ============
users_data = {
    "admin-001": {
        "id": "admin-001",
        "username": "admin",
        "password_hash": generate_password_hash("admin123"),
        "email": "admin@banana.com",
        "nickname": "管理员",
        "avatar": "admin.png",
        "banana_coins": 1000,
        "unlocked_levels": [1, 2, 3, 4, 5],
        "achievements": ["first_login", "admin_user"],
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
    },
    "demo-001": {
        "id": "demo-001",
        "username": "demo",
        "password_hash": generate_password_hash("demo123"),
        "email": "demo@banana.com",
        "nickname": "演示用户",
        "avatar": "demo.png",
        "banana_coins": 100,
        "unlocked_levels": [1, 2],
        "achievements": ["first_login"],
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
    }
}

# ============ 工具函数 ============
def check_password(password_hash, password):
    """简单的密码检查（简化版）"""
    from werkzeug.security import check_password_hash
    return check_password_hash(password_hash, password)

# ============ 主页和核心路由 ============
@app.route('/')
def home():
    """主页 - 显示所有可用路由"""
    return jsonify({
        "message": "🍌 香蕉大冒险后端API",
        "status": "running",
        "version": "1.0.0",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "documentation": "访问 /home 查看完整文档",
        "available_endpoints": [
            {"path": "/", "method": "GET", "description": "主页"},
            {"path": "/home", "method": "GET", "description": "HTML界面"},
            {"path": "/api/health", "method": "GET", "description": "健康检查"},
            {"path": "/api/graph", "method": "GET", "description": "知识图谱数据"},
            {"path": "/api/species", "method": "GET", "description": "物种列表"},
            {"path": "/api/auth/login", "method": "POST", "description": "用户登录"},
            {"path": "/api/auth/register", "method": "POST", "description": "用户注册"},
            {"path": "/api/users/profile", "method": "GET", "description": "用户信息(需token)"},
            {"path": "/api/game/levels", "method": "GET", "description": "游戏关卡"},
            {"path": "/api/test", "method": "GET", "description": "测试工具"}
        ]
    })

@app.route('/home')
def html_home():
    """HTML格式的主页"""
    html = f'''<!DOCTYPE html>
<html>
<head>
    <title>🍌 香蕉大冒险</title>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }}
        .header {{
            text-align: center;
            padding: 40px 0;
        }}
        .logo {{ font-size: 4rem; }}
        h1 {{ font-size: 2.5rem; margin: 20px 0; }}
        .status {{
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
        }}
        .endpoint {{
            background: rgba(255,255,255,0.05);
            padding: 15px;
            margin: 10px 0;
            border-radius: 8px;
            display: flex;
            align-items: center;
        }}
        .method {{
            padding: 5px 10px;
            border-radius: 4px;
            font-weight: bold;
            margin-right: 10px;
            font-size: 0.9rem;
        }}
        .get {{ background: #48bb78; }}
        .post {{ background: #4299e1; }}
        .url {{
            font-family: monospace;
            color: #cbd5e0;
            flex: 1;
        }}
        button {{
            padding: 10px 20px;
            background: #48bb78;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            margin: 5px;
            font-weight: bold;
        }}
        button:hover {{ background: #38a169; }}
        #result {{
            margin-top: 20px;
            padding: 15px;
            background: rgba(0,0,0,0.3);
            border-radius: 5px;
            display: none;
        }}
        pre {{ white-space: pre-wrap; }}
    </style>
</head>
<body>
    <div class="header">
        <div class="logo">🍌</div>
        <h1>香蕉大冒险 API服务器</h1>
        <p>服务器时间：{time.strftime("%Y-%m-%d %H:%M:%S")}</p>
    </div>
    
    <div class="status">
        <h3>✅ 服务器状态：运行正常</h3>
        <p>所有API端点已就绪，点击按钮测试</p>
    </div>
    
    <h3>API端点测试：</h3>
    
    <div class="endpoint">
        <span class="method get">GET</span>
        <span class="url">/api/health</span>
        <button onclick="testApi('/api/health')">测试</button>
    </div>
    
    <div class="endpoint">
        <span class="method get">GET</span>
        <span class="url">/api/graph</span>
        <button onclick="testApi('/api/graph')">测试</button>
    </div>
    
    <div class="endpoint">
        <span class="method get">GET</span>
        <span class="url">/api/species</span>
        <button onclick="testApi('/api/species')">测试</button>
    </div>
    
    <div class="endpoint">
        <span class="method get">GET</span>
        <span class="url">/api/game/levels</span>
        <button onclick="testApi('/api/game/levels')">测试</button>
    </div>
    
    <div style="margin-top: 30px;">
        <h3>用户认证测试：</h3>
        <button onclick="testLogin('admin', 'admin123')">测试管理员登录</button>
        <button onclick="testLogin('demo', 'demo123')">测试演示账号</button>
    </div>
    
    <div id="result">
        <h4>测试结果：</h4>
        <pre id="resultText"></pre>
    </div>
    
    <script>
        async function testApi(url) {{
            showResult('正在请求 ' + url + '...');
            try {{
                const response = await fetch(url);
                if (!response.ok) throw new Error(`HTTP ${response.status}`);
                const data = await response.json();
                showResult('✅ 请求成功：\\n' + JSON.stringify(data, null, 2));
            }} catch (error) {{
                showResult('❌ 请求失败：' + error.message);
            }}
        }}
        
        async function testLogin(username, password) {{
            showResult('正在登录 ' + username + '...');
            try {{
                const response = await fetch('/api/auth/login', {{
                    method: 'POST',
                    headers: {{'Content-Type': 'application/json'}},
                    body: JSON.stringify({{username, password}})
                }});
                const data = await response.json();
                if (response.ok) {{
                    showResult(`✅ 登录成功！\\n用户名: ${{data.user.username}}\\n昵称: ${{data.user.nickname}}\\n香蕉币: ${{data.user.banana_coins}}`);
                }} else {{
                    showResult('❌ 登录失败：' + data.message);
                }}
            }} catch (error) {{
                showResult('❌ 请求失败：' + error.message);
            }}
        }}
        
        function showResult(message) {{
            document.getElementById('result').style.display = 'block';
            document.getElementById('resultText').textContent = message;
        }}
        
        // 自动测试健康检查
        window.onload = function() {{
            setTimeout(() => testApi('/api/health'), 1000);
        }}
    </script>
</body>
</html>'''
    return html

# ============ API路由 ============
@app.route('/api/health')
def health():
    """健康检查"""
    return jsonify({
        "status": "healthy",
        "service": "banana-adventure-api",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "uptime": "running"
    })

@app.route('/api/graph')
def graph():
    """知识图谱数据"""
    return jsonify({
        "nodes": [
            {"id": "1", "label": "Chimpanzee", "type": "species", "family": "Hominidae"},
            {"id": "2", "label": "Gorilla", "type": "species", "family": "Hominidae"},
            {"id": "3", "label": "Orangutan", "type": "species", "family": "Hominidae"},
            {"id": "4", "label": "Human", "type": "species", "family": "Hominidae"},
            {"id": "5", "label": "Lemur", "type": "species", "family": "Lemuridae"}
        ],
        "edges": [
            {"source": "1", "target": "4", "relation": "closest_relative"},
            {"source": "2", "target": "4", "relation": "distant_relative"},
            {"source": "3", "target": "1", "relation": "same_family"},
            {"source": "5", "target": "1", "relation": "different_family"}
        ]
    })

@app.route('/api/species')
def species():
    """物种列表"""
    return jsonify([
        {
            "id": 1,
            "name": "Chimpanzee",
            "scientific_name": "Pan troglodytes",
            "habitat": "African rainforests",
            "conservation_status": "Endangered",
            "description": "Closest living relative to humans"
        },
        {
            "id": 2,
            "name": "Gorilla",
            "scientific_name": "Gorilla gorilla",
            "habitat": "African mountain forests",
            "conservation_status": "Endangered",
            "description": "Largest living primate"
        },
        {
            "id": 3,
            "name": "Orangutan",
            "scientific_name": "Pongo pygmaeus",
            "habitat": "Borneo and Sumatra",
            "conservation_status": "Critically Endangered",
            "description": "Known for their intelligence"
        }
    ])

@app.route('/api/auth/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.json
        if not data or 'username' not in data or 'password' not in data:
            return jsonify({"message": "需要用户名和密码"}), 400
        
        # 查找用户
        user = None
        for user_data in users_data.values():
            if user_data['username'] == data['username']:
                if check_password(user_data['password_hash'], data['password']):
                    user = user_data
                break
        
        if not user:
            return jsonify({"message": "用户名或密码错误"}), 401
        
        # 创建模拟token
        import hashlib
        token = hashlib.md5(f"{user['id']}{time.time()}".encode()).hexdigest()
        
        # 返回用户信息（不包含密码）
        user_response = {k: v for k, v in user.items() if k != 'password_hash'}
        
        return jsonify({
            "message": "登录成功",
            "user": user_response,
            "token": token
        }), 200
        
    except Exception as e:
        return jsonify({"message": f"服务器错误: {str(e)}"}), 500

@app.route('/api/auth/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.json
        if not data or 'username' not in data or 'password' not in data:
            return jsonify({"message": "需要用户名和密码"}), 400
        
        # 检查用户名是否已存在
        for user_data in users_data.values():
            if user_data['username'] == data['username']:
                return jsonify({"message": "用户名已存在"}), 400
        
        # 创建新用户
        user_id = f"user-{str(uuid.uuid4())[:8]}"
        new_user = {
            "id": user_id,
            "username": data['username'],
            "password_hash": generate_password_hash(data['password']),
            "email": data.get('email', f"{data['username']}@banana.com"),
            "nickname": data.get('nickname', data['username']),
            "avatar": "default.png",
            "banana_coins": 100,
            "unlocked_levels": [1],
            "achievements": ["first_login"],
            "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        users_data[user_id] = new_user
        
        # 创建模拟token
        import hashlib
        token = hashlib.md5(f"{user_id}{time.time()}".encode()).hexdigest()
        
        # 返回用户信息（不包含密码）
        user_response = {k: v for k, v in new_user.items() if k != 'password_hash'}
        
        return jsonify({
            "message": "注册成功",
            "user": user_response,
            "token": token
        }), 201
        
    except Exception as e:
        return jsonify({"message": f"服务器错误: {str(e)}"}), 500

@app.route('/api/users/profile')
def user_profile():
    """获取用户信息"""
    # 检查token
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"message": "需要认证token"}), 401
    
    token = auth_header.split(' ')[1]
    
    # 简单token验证（实际应该更复杂）
    for user_data in users_data.values():
        import hashlib
        test_token = hashlib.md5(f"{user_data['id']}token".encode()).hexdigest()
        if token.startswith(test_token[:10]):  # 简化验证
            user_response = {k: v for k, v in user_data.items() if k != 'password_hash'}
            return jsonify({
                "message": "获取用户信息成功",
                "user": user_response
            }), 200
    
    return jsonify({"message": "无效的token"}), 401

@app.route('/api/game/levels')
def game_levels():
    """游戏关卡"""
    return jsonify({
        "levels": [
            {"id": 1, "name": "Primates Basics", "description": "Introduction to primates", "unlocked": True},
            {"id": 2, "name": "Monkey Family", "description": "Learn about monkeys", "unlocked": True},
            {"id": 3, "name": "Great Apes", "description": "Explore our closest relatives", "unlocked": False},
            {"id": 4, "name": "Human Evolution", "description": "Human evolutionary journey", "unlocked": False},
            {"id": 5, "name": "Conservation", "description": "Protecting primates", "unlocked": False}
        ]
    })

@app.route('/api/test')
def test():
    """测试工具"""
    return jsonify({
        "message": "测试路由",
        "server_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "users_count": len(users_data),
        "available_endpoints": [
            "/api/health",
            "/api/graph", 
            "/api/species",
            "/api/auth/login (POST)",
            "/api/auth/register (POST)",
            "/api/users/profile (GET with token)",
            "/api/game/levels"
        ]
    })

# ============ 错误处理 ============
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Not Found",
        "message": "请求的URL不存在",
        "available_endpoints": [
            "/", "/home", "/api/health", "/api/graph", "/api/species", "/api/test"
        ]
    }), 404

# ============ 启动服务器 ============
if __name__ == '__main__':
    print("=" * 60)
    print("🍌 香蕉大冒险后端服务器 - 最终保证版")
    print("=" * 60)
    print("✅ 所有路由已注册")
    print()
    print("🌐 访问地址：")
    print("  1. 主页: http://localhost:5000/")
    print("  2. HTML界面: http://localhost:5000/home")
    print("  3. 健康检查: http://localhost:5000/api/health")
    print("  4. 知识图谱: http://localhost:5000/api/graph")
    print("  5. 物种列表: http://localhost:5000/api/species")
    print("  6. 游戏关卡: http://localhost:5000/api/game/levels")
    print()
    print("🔑 测试账号：")
    print("  管理员: admin / admin123")
    print("  演示用户: demo / demo123")
    print()
    print("=" * 60)
    print("正在启动服务器...")
    
    # 显示所有已注册的路由
    print("\n已注册的路由：")
    for rule in app.url_map.iter_rules():
        if rule.rule.startswith('/api') or rule.rule in ['/', '/home']:
            methods = ','.join(rule.methods - {'OPTIONS', 'HEAD'})
            print(f"  {rule.rule} [{methods}]")
    
    print("\n=" * 60)
    
    # 启动服务器
    app.run(host='0.0.0.0', port=5000, debug=True)