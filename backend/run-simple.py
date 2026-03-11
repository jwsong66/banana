#!/usr/bin/env python3
"""
香蕉大冒险后端启动文件 - 完整版
包含所有必要的路由和功能
"""
import os
import sys
import time
from flask import Flask, jsonify, request
from flask_cors import CORS

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 尝试导入本地模块，如果失败则创建模拟版本
try:
    from app.services.user_service import user_service
    from app.services.jwt_service import jwt_service
    HAS_LOCAL_MODULES = True
except ImportError:
    HAS_LOCAL_MODULES = False
    print("⚠️  警告: 使用模拟的用户服务")

def create_app():
    """创建Flask应用"""
    app = Flask(__name__)
    CORS(app)
    
    # 配置
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    app.config['JSON_AS_ASCII'] = False  # 支持中文
    
    # ============ 主页和状态路由 ============
    @app.route('/')
    def home():
        """JSON格式的主页"""
        return jsonify({
            "message": "🍌 香蕉大冒险后端API",
            "status": "running",
            "version": "1.0.0",
            "mode": "development",
            "database": "json_file" if HAS_LOCAL_MODULES else "simulation",
            "endpoints": {
                "主页": "/",
                "HTML界面": "/home",
                "健康检查": "/api/health",
                "知识图谱": "/api/graph",
                "物种列表": "/api/species",
                "用户注册": "/api/auth/register (POST)",
                "用户登录": "/api/auth/login (POST)",
                "用户信息": "/api/users/profile (GET, 需登录)",
                "游戏状态": "/api/game/status",
                "测试路由": "/api/test"
            },
            "test_accounts": {
                "管理员": "admin / admin123",
                "演示用户": "demo / demo123"
            }
        })
    
    @app.route('/home')
    def html_home():
        """HTML格式的主页"""
        html = '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>🍌 香蕉大冒险 - API服务器</title>
            <meta charset="utf-8">
            <style>
                body {
                    font-family: Arial, sans-serif;
                    max-width: 1200px;
                    margin: 0 auto;
                    padding: 20px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    min-height: 100vh;
                }
                .header {
                    text-align: center;
                    padding: 40px 0;
                }
                .logo {
                    font-size: 4rem;
                }
                h1 {
                    font-size: 2.5rem;
                    margin: 20px 0;
                }
                .subtitle {
                    font-size: 1.2rem;
                    opacity: 0.9;
                }
                .status {
                    background: rgba(255,255,255,0.1);
                    padding: 20px;
                    border-radius: 10px;
                    margin: 20px 0;
                }
                .endpoints {
                    display: grid;
                    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
                    gap: 15px;
                    margin: 30px 0;
                }
                .endpoint {
                    background: rgba(255,255,255,0.1);
                    padding: 15px;
                    border-radius: 8px;
                    transition: transform 0.2s;
                }
                .endpoint:hover {
                    transform: translateY(-3px);
                }
                .method {
                    display: inline-block;
                    padding: 3px 8px;
                    border-radius: 4px;
                    font-size: 0.8rem;
                    font-weight: bold;
                    margin-right: 8px;
                }
                .get { background: #48bb78; }
                .post { background: #4299e1; }
                .url {
                    font-family: monospace;
                    color: #cbd5e0;
                }
                .test-area {
                    background: rgba(255,255,255,0.1);
                    padding: 20px;
                    border-radius: 10px;
                    margin-top: 30px;
                }
                button {
                    padding: 10px 20px;
                    background: #48bb78;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    margin: 5px;
                    font-weight: bold;
                }
                button:hover {
                    background: #38a169;
                }
                #result {
                    margin-top: 20px;
                    padding: 15px;
                    background: rgba(0,0,0,0.3);
                    border-radius: 5px;
                    white-space: pre-wrap;
                    display: none;
                }
                footer {
                    text-align: center;
                    margin-top: 40px;
                    opacity: 0.8;
                    font-size: 0.9rem;
                }
            </style>
        </head>
        <body>
            <div class="header">
                <div class="logo">🍌</div>
                <h1>香蕉大冒险 API服务器</h1>
                <p class="subtitle">灵长类动物知识学习系统 | 开发模式</p>
            </div>
            
            <div class="status">
                <h3>服务器状态</h3>
                <p>✅ 运行中 | 模式: 开发 | 数据库: ''' + ("JSON文件" if HAS_LOCAL_MODULES else "模拟") + '''</p>
            </div>
            
            <div class="endpoints">
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <span class="url">/api/health</span>
                    <p>健康检查</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <span class="url">/api/graph</span>
                    <p>知识图谱数据</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <span class="url">/api/species</span>
                    <p>物种列表</p>
                </div>
                <div class="endpoint">
                    <span class="method post">POST</span>
                    <span class="url">/api/auth/login</span>
                    <p>用户登录</p>
                </div>
                <div class="endpoint">
                    <span class="method post">POST</span>
                    <span class="url">/api/auth/register</span>
                    <p>用户注册</p>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <span class="url">/api/users/profile</span>
                    <p>用户信息 (需令牌)</p>
                </div>
            </div>
            
            <div class="test-area">
                <h3>API测试</h3>
                <button onclick="testHealth()">测试健康检查</button>
                <button onclick="testGraph()">测试知识图谱</button>
                <button onclick="testLogin('admin', 'admin123')">测试管理员登录</button>
                <button onclick="testLogin('demo', 'demo123')">测试演示账号</button>
                
                <div id="result"></div>
            </div>
            
            <footer>
                <p>© 2024 香蕉大冒险 | 开发版本 1.0.0</p>
                <p>前端应用: <a href="http://localhost:3000" style="color: #48bb78;">http://localhost:3000</a></p>
            </footer>
            
            <script>
                async function testHealth() {
                    showResult('正在测试健康检查...');
                    try {
                        const response = await fetch('/api/health');
                        const data = await response.json();
                        showResult('✅ 健康检查通过\\n' + JSON.stringify(data, null, 2));
                    } catch (error) {
                        showResult('❌ 请求失败: ' + error.message);
                    }
                }
                
                async function testGraph() {
                    showResult('正在获取知识图谱...');
                    try {
                        const response = await fetch('/api/graph');
                        const data = await response.json();
                        showResult('✅ 知识图谱数据\\n节点数: ' + data.nodes.length + '\\n关系数: ' + data.edges.length);
                    } catch (error) {
                        showResult('❌ 请求失败: ' + error.message);
                    }
                }
                
                async function testLogin(username, password) {
                    showResult('正在登录 ' + username + '...');
                    try {
                        const response = await fetch('/api/auth/login', {
                            method: 'POST',
                            headers: {'Content-Type': 'application/json'},
                            body: JSON.stringify({username, password})
                        });
                        const data = await response.json();
                        if (response.ok) {
                            showResult('✅ 登录成功!\\n用户: ' + data.user.username + '\\n昵称: ' + data.user.nickname + '\\n香蕉币: ' + data.user.banana_coins);
                        } else {
                            showResult('❌ 登录失败: ' + data.message);
                        }
                    } catch (error) {
                        showResult('❌ 请求失败: ' + error.message);
                    }
                }
                
                function showResult(message) {
                    document.getElementById('result').style.display = 'block';
                    document.getElementById('result').innerHTML = message;
                }
            </script>
        </body>
        </html>
        '''
        return html
    
    @app.route('/api/health')
    def health():
        """健康检查"""
        return jsonify({
            "status": "healthy",
            "service": "banana-adventure-api",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "uptime": "running"
        })
    
    # ============ 认证相关路由 ============
    @app.route('/api/auth/register', methods=['POST'])
    def register():
        """用户注册"""
        data = request.json
        
        if not data or 'username' not in data or 'password' not in data:
            return jsonify({"message": "缺少用户名或密码"}), 400
        
        if HAS_LOCAL_MODULES:
            # 使用真实用户服务
            user, error = user_service.create_user(
                username=data['username'],
                email=data.get('email', f"{data['username']}@example.com"),
                password=data['password'],
                nickname=data.get('nickname', data['username'])
            )
            
            if error:
                return jsonify({"message": error}), 400
            
            token = jwt_service.create_token(user.id, user.username)
            
            return jsonify({
                "message": "注册成功",
                "user": user.to_dict(),
                "token": token
            }), 201
        else:
            # 模拟注册
            return jsonify({
                "message": "注册成功 (模拟)",
                "user": {
                    "id": "sim-user-" + str(int(time.time())),
                    "username": data['username'],
                    "nickname": data.get('nickname', data['username']),
                    "email": data.get('email', f"{data['username']}@example.com"),
                    "banana_coins": 100,
                    "unlocked_levels": [1]
                },
                "token": "sim-token-" + data['username']
            }), 201
    
    @app.route('/api/auth/login', methods=['POST'])
    def login():
        """用户登录"""
        data = request.json
        
        if not data or 'username' not in data or 'password' not in data:
            return jsonify({"message": "缺少用户名或密码"}), 400
        
        if HAS_LOCAL_MODULES:
            # 使用真实用户服务
            user, error = user_service.authenticate_user(data['username'], data['password'])
            
            if error:
                return jsonify({"message": error}), 401
            
            token = jwt_service.create_token(user.id, user.username)
            
            return jsonify({
                "message": "登录成功",
                "user": user.to_dict(),
                "token": token
            }), 200
        else:
            # 模拟登录
            if data['username'] == 'admin' and data['password'] == 'admin123':
                return jsonify({
                    "message": "登录成功 (模拟)",
                    "user": {
                        "id": "admin-001",
                        "username": "admin",
                        "nickname": "管理员",
                        "email": "admin@banana.com",
                        "banana_coins": 1000,
                        "unlocked_levels": [1, 2, 3, 4, 5],
                        "achievements": ["first_login", "admin_user"]
                    },
                    "token": "sim-token-admin"
                }), 200
            elif data['username'] == 'demo' and data['password'] == 'demo123':
                return jsonify({
                    "message": "登录成功 (模拟)",
                    "user": {
                        "id": "demo-001",
                        "username": "demo",
                        "nickname": "演示用户",
                        "email": "demo@banana.com",
                        "banana_coins": 100,
                        "unlocked_levels": [1, 2],
                        "achievements": ["first_login"]
                    },
                    "token": "sim-token-demo"
                }), 200
            else:
                return jsonify({"message": "用户名或密码错误"}), 401
    
    # ============ 用户相关路由 ============
    @app.route('/api/users/profile')
    def get_profile():
        """获取用户信息"""
        # 检查认证令牌
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"message": "需要认证令牌"}), 401
        
        token = auth_header.split(' ')[1]
        
        if HAS_LOCAL_MODULES:
            # 验证令牌
            payload, error = jwt_service.verify_token(token)
            if error:
                return jsonify({"message": error}), 401
            
            user = user_service.get_user_by_id(payload['user_id'])
            if not user:
                return jsonify({"message": "用户不存在"}), 404
            
            return jsonify({
                "message": "获取用户信息成功",
                "user": user.to_dict()
            }), 200
        else:
            # 模拟令牌验证
            if token.startswith('sim-token-'):
                username = token.replace('sim-token-', '')
                if username == 'admin':
                    return jsonify({
                        "message": "获取用户信息成功 (模拟)",
                        "user": {
                            "id": "admin-001",
                            "username": "admin",
                            "nickname": "管理员",
                            "banana_coins": 1000,
                            "unlocked_levels": [1, 2, 3, 4, 5]
                        }
                    }), 200
                else:
                    return jsonify({
                        "message": "获取用户信息成功 (模拟)",
                        "user": {
                            "id": "user-001",
                            "username": username,
                            "nickname": username,
                            "banana_coins": 100,
                            "unlocked_levels": [1]
                        }
                    }), 200
            else:
                return jsonify({"message": "无效的令牌"}), 401
    
    # ============ 知识图谱相关路由 ============
    @app.route('/api/graph')
    def get_graph():
        """获取知识图谱数据"""
        return jsonify({
            "nodes": [
                {"id": "1", "label": "Chimpanzee", "type": "species", "family": "Hominidae", "description": "Closest relative to humans"},
                {"id": "2", "label": "Gorilla", "type": "species", "family": "Hominidae", "description": "Largest primate"},
                {"id": "3", "label": "Orangutan", "type": "species", "family": "Hominidae", "description": "Lives in Southeast Asia"},
                {"id": "4", "label": "Human", "type": "species", "family": "Hominidae", "description": "Homo sapiens"},
                {"id": "5", "label": "Lemur", "type": "species", "family": "Lemuridae", "description": "Endemic to Madagascar"}
            ],
            "edges": [
                {"source": "1", "target": "4", "type": "closest_relative", "label": "Closest Relative"},
                {"source": "2", "target": "4", "type": "distant_relative", "label": "Distant Relative"},
                {"source": "3", "target": "1", "type": "same_family", "label": "Same Family"},
                {"source": "5", "target": "1", "type": "different_family", "label": "Different Family"}
            ],
            "total_nodes": 5,
            "total_edges": 4
        })
    
    @app.route('/api/species')
    def get_species():
        """获取物种列表"""
        return jsonify([
            {
                "id": 1,
                "name": "Chimpanzee",
                "scientific_name": "Pan troglodytes",
                "habitat": "African rainforests",
                "conservation_status": "Endangered",
                "description": "Humans' closest living relative"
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
    
    # ============ 游戏相关路由 ============
    @app.route('/api/game/status')
    def game_status():
        """游戏状态"""
        return jsonify({
            "game_name": "Banana Adventure",
            "version": "1.0.0",
            "status": "active",
            "total_levels": 5,
            "features": [
                "Knowledge Graph Exploration",
                "Gamified Learning",
                "Achievement System",
                "Personalized Learning Path"
            ],
            "current_players": 2  # 模拟数据
        })
    
    @app.route('/api/game/levels')
    def get_levels():
        """获取游戏关卡"""
        return jsonify({
            "levels": [
                {"id": 1, "name": "Primate Basics", "description": "Introduction to primates", "unlocked": True, "reward": 50},
                {"id": 2, "name": "Monkey Family", "description": "Learn about monkeys", "unlocked": True, "reward": 75},
                {"id": 3, "name": "Great Apes", "description": "Explore our closest relatives", "unlocked": False, "reward": 100},
                {"id": 4, "name": "Human Evolution", "description": "Human evolutionary journey", "unlocked": False, "reward": 150},
                {"id": 5, "name": "Conservation", "description": "Protecting primates", "unlocked": False, "reward": 200}
            ]
        })
    
    # ============ 测试和工具路由 ============
    @app.route('/api/test')
    def test_index():
        """测试路由首页"""
        return jsonify({
            "message": "测试路由",
            "available_tests": [
                {"url": "/api/test/echo", "method": "GET/POST", "description": "回显测试"},
                {"url": "/api/test/headers", "method": "GET", "description": "查看请求头"},
                {"url": "/api/test/users", "method": "GET", "description": "查看用户列表"},
                {"url": "/api/test/health", "method": "GET", "description": "详细健康检查"}
            ]
        })
    
    @app.route('/api/test/echo', methods=['GET', 'POST'])
    def echo():
        """回显测试"""
        if request.method == 'POST':
            data = request.json if request.is_json else request.form.to_dict()
            return jsonify({
                "message": "收到POST请求",
                "data": data,
                "headers": dict(request.headers),
                "method": "POST"
            })
        else:
            return jsonify({
                "message": "这是一个GET请求",
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "method": "GET",
                "query_params": dict(request.args)
            })
    
    @app.route('/api/test/headers')
    def show_headers():
        """显示请求头"""
        return jsonify({
            "your_headers": dict(request.headers),
            "your_ip": request.remote_addr,
            "request_method": request.method
        })
    
    @app.route('/api/test/health')
    def detailed_health():
        """详细健康检查"""
        import platform
        return jsonify({
            "status": "healthy",
            "service": "banana-adventure-api",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "server_info": {
                "python_version": platform.python_version(),
                "platform": platform.platform(),
                "flask": "2.3.3"
            },
            "features": {
                "authentication": HAS_LOCAL_MODULES,
                "database": HAS_LOCAL_MODULES,
                "jwt": HAS_LOCAL_MODULES
            }
        })
    
    @app.route('/api/test/users')
    def list_users():
        """列出所有用户"""
        if HAS_LOCAL_MODULES:
            users = []
            for user in user_service.users.values():
                users.append({
                    "id": user.id,
                    "username": user.username,
                    "nickname": user.nickname,
                    "banana_coins": user.banana_coins,
                    "unlocked_levels": user.unlocked_levels
                })
            return jsonify({
                "message": "用户列表",
                "count": len(users),
                "users": users
            })
        else:
            return jsonify({
                "message": "模拟用户列表",
                "users": [
                    {"id": "admin-001", "username": "admin", "nickname": "管理员", "banana_coins": 1000},
                    {"id": "demo-001", "username": "demo", "nickname": "演示用户", "banana_coins": 100},
                    {"id": "sim-001", "username": "sim_user", "nickname": "模拟用户", "banana_coins": 50}
                ]
            })
    
    # ============ 错误处理 ============
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "未找到",
            "message": "请求的URL不存在",
            "url": request.url,
            "available_endpoints": ["/", "/api/health", "/api/graph", "/api/auth/login"]
        }), 404
    
    @app.errorhandler(500)
    def server_error(error):
        return jsonify({
            "error": "服务器内部错误",
            "message": str(error) if app.debug else "服务器出现问题",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }), 500
    
    return app

if __name__ == '__main__':
    # 创建应用
    app = create_app()
    
    # 获取端口
    port = int(os.environ.get('PORT', 5000))
    
    print("=" * 60)
    print("🍌 香蕉大冒险后端服务器")
    print("=" * 60)
    print(f"🌐 地址: http://localhost:{port}")
    print(f"🏠 主页: http://localhost:{port}/home")
    print(f"📊 健康检查: http://localhost:{port}/api/health")
    print("=" * 60)
    print("🔑 测试账号:")
    print("  管理员: admin / admin123")
    print("  演示用户: demo / demo123")
    print("=" * 60)
    print("🚀 主要API端点:")
    print("  /api/graph     - 知识图谱数据")
    print("  /api/species   - 物种列表")
    print("  /api/auth/login - 用户登录")
    print("  /api/test      - 测试路由")
    print("=" * 60)
    
    # 启动服务器
    app.run(host='0.0.0.0', port=port, debug=True)