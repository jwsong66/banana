"""
香蕉大冒险 - 完整功能后端
禁用自动重启，保证所有路由可用
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import time
import json
import uuid
from werkzeug.security import generate_password_hash, check_password_hash

# 创建应用
app = Flask(__name__)
CORS(app)  # 允许跨域

# ============ 数据存储 ============
class DataStore:
    """简单的数据存储"""
    
    def __init__(self):
        self.users = self._create_default_users()
        self.species = self._create_species_data()
        self.levels = self._create_levels_data()
    
    def _create_default_users(self):
        """创建默认用户"""
        return {
            "admin-001": {
                "id": "admin-001",
                "username": "admin",
                "password_hash": generate_password_hash("admin123"),
                "email": "admin@banana.com",
                "nickname": "系统管理员",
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
    
    def _create_species_data(self):
        """创建物种数据"""
        return [
            {
                "id": 1,
                "name": "黑猩猩",
                "scientific_name": "Pan troglodytes",
                "family": "人科",
                "habitat": "非洲热带雨林",
                "conservation_status": "濒危",
                "description": "人类的最近亲属，拥有高度的智力和复杂的社会结构",
                "image_url": "https://example.com/chimpanzee.jpg"
            },
            {
                "id": 2,
                "name": "大猩猩",
                "scientific_name": "Gorilla gorilla",
                "family": "人科",
                "habitat": "非洲山地森林",
                "conservation_status": "濒危",
                "description": "最大的灵长类动物，力量强大但性格温和",
                "image_url": "https://example.com/gorilla.jpg"
            },
            {
                "id": 3,
                "name": "猩猩",
                "scientific_name": "Pongo pygmaeus",
                "family": "人科",
                "habitat": "婆罗洲和苏门答腊",
                "conservation_status": "极危",
                "description": "亚洲唯一的类人猿，擅长在树上生活",
                "image_url": "https://example.com/orangutan.jpg"
            },
            {
                "id": 4,
                "name": "长臂猿",
                "scientific_name": "Hylobatidae",
                "family": "长臂猿科",
                "habitat": "东南亚热带森林",
                "conservation_status": "濒危",
                "description": "以优美的臂摆移动和响亮的叫声闻名",
                "image_url": "https://example.com/gibbon.jpg"
            },
            {
                "id": 5,
                "name": "狐猴",
                "scientific_name": "Lemur catta",
                "family": "狐猴科",
                "habitat": "马达加斯加",
                "conservation_status": "濒危",
                "description": "马达加斯加特有的灵长类动物，拥有独特的外貌",
                "image_url": "https://example.com/lemur.jpg"
            }
        ]
    
    def _create_levels_data(self):
        """创建关卡数据"""
        return [
            {
                "id": 1,
                "name": "灵长类动物入门",
                "description": "了解什么是灵长类动物",
                "difficulty": "简单",
                "questions_count": 5,
                "reward_coins": 50,
                "unlocked": True,
                "completed": False
            },
            {
                "id": 2,
                "name": "猴科动物",
                "description": "认识各种猴子",
                "difficulty": "简单",
                "questions_count": 6,
                "reward_coins": 75,
                "unlocked": True,
                "completed": False
            },
            {
                "id": 3,
                "name": "类人猿",
                "description": "探索我们的近亲",
                "difficulty": "中等",
                "questions_count": 8,
                "reward_coins": 100,
                "unlocked": False,
                "completed": False
            },
            {
                "id": 4,
                "name": "人类进化",
                "description": "了解人类的进化历程",
                "difficulty": "中等",
                "questions_count": 10,
                "reward_coins": 150,
                "unlocked": False,
                "completed": False
            },
            {
                "id": 5,
                "name": "保护现状",
                "description": "了解灵长类动物的保护现状",
                "difficulty": "困难",
                "questions_count": 12,
                "reward_coins": 200,
                "unlocked": False,
                "completed": False
            }
        ]

# 创建数据存储实例
data_store = DataStore()

# ============ 工具函数 ============
def generate_token(user_id):
    """生成简单的token"""
    return f"token-{user_id}-{int(time.time())}"

def verify_token(token):
    """验证token"""
    if token and token.startswith("token-"):
        parts = token.split("-")
        if len(parts) >= 2:
            user_id = parts[1]
            return user_id
    return None

# ============ 主页和核心路由 ============
@app.route('/')
def home():
    """主页"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>🍌 香蕉大冒险 - 后端服务器</title>
        <meta charset="utf-8">
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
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
                animation: bounce 2s infinite;
            }
            @keyframes bounce {
                0%, 100% { transform: translateY(0); }
                50% { transform: translateY(-10px); }
            }
            h1 {
                font-size: 3rem;
                margin: 20px 0;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }
            .dashboard {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 20px;
                margin: 40px 0;
            }
            .card {
                background: rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(10px);
                border-radius: 15px;
                padding: 25px;
                transition: transform 0.3s ease, box-shadow 0.3s ease;
            }
            .card:hover {
                transform: translateY(-5px);
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            }
            .card h3 {
                display: flex;
                align-items: center;
                gap: 10px;
                margin-bottom: 15px;
                color: #48bb78;
            }
            .endpoint {
                background: rgba(255, 255, 255, 0.05);
                padding: 12px;
                border-radius: 8px;
                margin: 8px 0;
                display: flex;
                align-items: center;
            }
            .method {
                padding: 4px 8px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 0.8rem;
                margin-right: 10px;
                min-width: 50px;
                text-align: center;
            }
            .get { background: #48bb78; }
            .post { background: #4299e1; }
            .put { background: #ed8936; }
            .url {
                font-family: 'Courier New', monospace;
                flex: 1;
                color: #cbd5e0;
            }
            .test-btn {
                padding: 8px 16px;
                background: #48bb78;
                color: white;
                border: none;
                border-radius: 20px;
                cursor: pointer;
                font-weight: bold;
                transition: background 0.3s ease;
            }
            .test-btn:hover {
                background: #38a169;
            }
            #result {
                margin-top: 20px;
                padding: 20px;
                background: rgba(0,0,0,0.3);
                border-radius: 10px;
                display: none;
            }
            pre {
                white-space: pre-wrap;
                word-wrap: break-word;
                font-family: 'Courier New', monospace;
            }
            footer {
                text-align: center;
                margin-top: 40px;
                opacity: 0.8;
                font-size: 0.9rem;
            }
            .quick-test {
                display: flex;
                gap: 10px;
                flex-wrap: wrap;
                margin-top: 20px;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <div class="logo">🍌</div>
            <h1>香蕉大冒险后端服务器</h1>
            <p>灵长类动物知识学习系统 | 版本 1.0.0</p>
            <p>服务器时间: ''' + time.strftime("%Y-%m-%d %H:%M:%S") + '''</p>
        </div>
        
        <div class="dashboard">
            <div class="card">
                <h3>🔐 用户认证</h3>
                <div class="endpoint">
                    <span class="method post">POST</span>
                    <span class="url">/api/auth/register</span>
                    <button class="test-btn" onclick="testRegister()">测试</button>
                </div>
                <div class="endpoint">
                    <span class="method post">POST</span>
                    <span class="url">/api/auth/login</span>
                    <button class="test-btn" onclick="testLogin()">测试</button>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <span class="url">/api/users/profile</span>
                    <button class="test-btn" onclick="testProfile()">测试</button>
                </div>
            </div>
            
            <div class="card">
                <h3>🧬 知识图谱</h3>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <span class="url">/api/graph</span>
                    <button class="test-btn" onclick="testGraph()">测试</button>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <span class="url">/api/species</span>
                    <button class="test-btn" onclick="testSpecies()">测试</button>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <span class="url">/api/species/&lt;id&gt;</span>
                    <button class="test-btn" onclick="testSpeciesDetail()">测试</button>
                </div>
            </div>
            
            <div class="card">
                <h3>🎮 游戏功能</h3>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <span class="url">/api/game/levels</span>
                    <button class="test-btn" onclick="testLevels()">测试</button>
                </div>
                <div class="endpoint">
                    <span class="method get">GET</span>
                    <span class="url">/api/game/questions/&lt;level&gt;</span>
                    <button class="test-btn" onclick="testQuestions()">测试</button>
                </div>
                <div class="endpoint">
                    <span class="method post">POST</span>
                    <span class="url">/api/game/submit</span>
                    <button class="test-btn" onclick="testSubmit()">测试</button>
                </div>
            </div>
        </div>
        
        <div class="card">
            <h3>⚡ 快速测试</h3>
            <div class="quick-test">
                <button class="test-btn" onclick="testHealth()">健康检查</button>
                <button class="test-btn" onclick="testLoginAsAdmin()">管理员登录</button>
                <button class="test-btn" onclick="testLoginAsDemo()">演示用户登录</button>
                <button class="test-btn" onclick="testAllEndpoints()">测试所有端点</button>
            </div>
        </div>
        
        <div id="result">
            <h3>📊 测试结果</h3>
            <pre id="resultText"></pre>
        </div>
        
        <footer>
            <p>© 2024 香蕉大冒险 | 开发环境 | 后端API服务器</p>
            <p>前端应用: <a href="http://localhost:3000" style="color: #48bb78;">http://localhost:3000</a></p>
        </footer>
        
        <script>
            let currentToken = null;
            
            function showResult(message, isError = false) {
                const resultDiv = document.getElementById('result');
                const resultText = document.getElementById('resultText');
                resultDiv.style.display = 'block';
                resultText.textContent = message;
                resultDiv.style.background = isError ? 
                    'rgba(220, 38, 38, 0.3)' : 'rgba(0, 0, 0, 0.3)';
            }
            
            async function testApi(method, url, data = null) {
                try {
                    const options = {
                        method: method,
                        headers: {'Content-Type': 'application/json'}
                    };
                    if (currentToken) {
                        options.headers['Authorization'] = 'Bearer ' + currentToken;
                    }
                    if (data) {
                        options.body = JSON.stringify(data);
                    }
                    
                    showResult(`${method} ${url}...`);
                    const response = await fetch(url, options);
                    const result = await response.json();
                    
                    if (response.ok) {
                        showResult(`✅ 成功 (${response.status})\\n` + JSON.stringify(result, null, 2));
                    } else {
                        showResult(`❌ 失败 (${response.status})\\n` + JSON.stringify(result, null, 2), true);
                    }
                    return result;
                } catch (error) {
                    showResult(`❌ 请求失败: ${error.message}`, true);
                    return null;
                }
            }
            
            // 测试函数
            async function testHealth() {
                await testApi('GET', '/api/health');
            }
            
            async function testRegister() {
                const username = 'test_' + Math.floor(Math.random() * 10000);
                await testApi('POST', '/api/auth/register', {
                    username: username,
                    password: 'test123',
                    email: username + '@example.com',
                    nickname: '测试用户'
                });
            }
            
            async function testLogin() {
                const result = await testApi('POST', '/api/auth/login', {
                    username: 'demo',
                    password: 'demo123'
                });
                if (result && result.token) {
                    currentToken = result.token;
                    showResult(`✅ 登录成功，token已保存`);
                }
            }
            
            async function testLoginAsAdmin() {
                const result = await testApi('POST', '/api/auth/login', {
                    username: 'admin',
                    password: 'admin123'
                });
                if (result && result.token) {
                    currentToken = result.token;
                    showResult(`✅ 管理员登录成功，token已保存`);
                }
            }
            
            async function testLoginAsDemo() {
                const result = await testApi('POST', '/api/auth/login', {
                    username: 'demo',
                    password: 'demo123'
                });
                if (result && result.token) {
                    currentToken = result.token;
                    showResult(`✅ 演示用户登录成功，token已保存`);
                }
            }
            
            async function testProfile() {
                if (!currentToken) {
                    showResult('❌ 请先登录获取token', true);
                    return;
                }
                await testApi('GET', '/api/users/profile');
            }
            
            async function testGraph() {
                await testApi('GET', '/api/graph');
            }
            
            async function testSpecies() {
                await testApi('GET', '/api/species');
            }
            
            async function testSpeciesDetail() {
                await testApi('GET', '/api/species/1');
            }
            
            async function testLevels() {
                await testApi('GET', '/api/game/levels');
            }
            
            async function testQuestions() {
                await testApi('GET', '/api/game/questions/1');
            }
            
            async function testSubmit() {
                await testApi('POST', '/api/game/submit', {
                    level_id: 1,
                    answers: [{question_id: 1, answer: 'A'}]
                });
            }
            
            async function testAllEndpoints() {
                showResult('开始测试所有端点...');
                await testHealth();
                await new Promise(resolve => setTimeout(resolve, 500));
                await testGraph();
                await new Promise(resolve => setTimeout(resolve, 500));
                await testSpecies();
                await new Promise(resolve => setTimeout(resolve, 500));
                await testLoginAsDemo();
                await new Promise(resolve => setTimeout(resolve, 500));
                if (currentToken) {
                    await testProfile();
                    await testLevels();
                }
                showResult('✅ 所有端点测试完成！');
            }
            
            // 自动测试
            window.onload = function() {
                setTimeout(() => {
                    showResult('🚀 服务器已就绪，点击按钮开始测试');
                }, 1000);
            }
        </script>
    </body>
    </html>
    '''

@app.route('/api/health')
def health():
    """健康检查"""
    return jsonify({
        "status": "healthy",
        "service": "banana-adventure-api",
        "version": "1.0.0",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "features": ["authentication", "knowledge_graph", "gamification"],
        "users_count": len(data_store.users),
        "species_count": len(data_store.species)
    })

# ============ 用户认证API ============
@app.route('/api/auth/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.json
        if not data:
            return jsonify({"message": "需要请求数据"}), 400
        
        # 验证字段
        required = ['username', 'password']
        for field in required:
            if field not in data:
                return jsonify({"message": f"缺少必填字段: {field}"}), 400
        
        # 检查用户名是否已存在
        for user in data_store.users.values():
            if user['username'] == data['username']:
                return jsonify({"message": "用户名已存在"}), 400
        
        # 创建用户
        user_id = f"user-{str(uuid.uuid4())[:8]}"
        new_user = {
            "id": user_id,
            "username": data['username'],
            "password_hash": generate_password_hash(data['password']),
            "email": data.get('email', f"{data['username']}@banana.com"),
            "nickname": data.get('nickname', data['username']),
            "avatar": data.get('avatar', 'default.png'),
            "banana_coins": 100,
            "unlocked_levels": [1],
            "achievements": ["first_login"],
            "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        data_store.users[user_id] = new_user
        
        # 生成token
        token = generate_token(user_id)
        
        # 返回用户信息（不包含密码）
        user_response = {k: v for k, v in new_user.items() if k != 'password_hash'}
        
        return jsonify({
            "message": "注册成功",
            "user": user_response,
            "token": token
        }), 201
        
    except Exception as e:
        return jsonify({"message": f"服务器错误: {str(e)}"}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.json
        if not data:
            return jsonify({"message": "需要请求数据"}), 400
        
        # 验证字段
        if 'username' not in data or 'password' not in data:
            return jsonify({"message": "需要用户名和密码"}), 400
        
        # 查找用户
        user = None
        for user_data in data_store.users.values():
            if user_data['username'] == data['username']:
                if check_password_hash(user_data['password_hash'], data['password']):
                    user = user_data
                break
        
        if not user:
            return jsonify({"message": "用户名或密码错误"}), 401
        
        # 生成token
        token = generate_token(user['id'])
        
        # 返回用户信息（不包含密码）
        user_response = {k: v for k, v in user.items() if k != 'password_hash'}
        
        return jsonify({
            "message": "登录成功",
            "user": user_response,
            "token": token
        }), 200
        
    except Exception as e:
        return jsonify({"message": f"服务器错误: {str(e)}"}), 500

@app.route('/api/users/profile', methods=['GET'])
def get_profile():
    """获取用户信息"""
    try:
        # 验证token
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"message": "需要认证token"}), 401
        
        token = auth_header.split(' ')[1]
        user_id = verify_token(token)
        
        if not user_id:
            return jsonify({"message": "无效的token"}), 401
        
        # 获取用户
        user = data_store.users.get(user_id)
        if not user:
            return jsonify({"message": "用户不存在"}), 404
        
        # 返回用户信息（不包含密码）
        user_response = {k: v for k, v in user.items() if k != 'password_hash'}
        
        return jsonify({
            "message": "获取用户信息成功",
            "user": user_response
        }), 200
        
    except Exception as e:
        return jsonify({"message": f"服务器错误: {str(e)}"}), 500

# ============ 知识图谱API ============
@app.route('/api/graph', methods=['GET'])
def get_graph():
    """获取知识图谱数据"""
    return jsonify({
        "nodes": [
            {"id": "1", "label": "黑猩猩", "type": "species", "family": "人科", "size": 30},
            {"id": "2", "label": "大猩猩", "type": "species", "family": "人科", "size": 35},
            {"id": "3", "label": "猩猩", "type": "species", "family": "人科", "size": 28},
            {"id": "4", "label": "人类", "type": "species", "family": "人科", "size": 40},
            {"id": "5", "label": "狐猴", "type": "species", "family": "狐猴科", "size": 20},
            {"id": "6", "label": "长臂猿", "type": "species", "family": "长臂猿科", "size": 22}
        ],
        "edges": [
            {"source": "1", "target": "4", "label": "最近亲属", "strength": 0.9},
            {"source": "2", "target": "4", "label": "远亲", "strength": 0.7},
            {"source": "3", "target": "1", "label": "同科", "strength": 0.8},
            {"source": "5", "target": "1", "label": "不同科", "strength": 0.3},
            {"source": "6", "target": "1", "label": "不同科", "strength": 0.4}
        ]
    })

@app.route('/api/species', methods=['GET'])
def get_species_list():
    """获取所有物种"""
    return jsonify({
        "species": data_store.species,
        "total": len(data_store.species)
    })

@app.route('/api/species/<int:species_id>', methods=['GET'])
def get_species_detail(species_id):
    """获取特定物种详情"""
    species = next((s for s in data_store.species if s['id'] == species_id), None)
    if not species:
        return jsonify({"message": "物种不存在"}), 404
    
    return jsonify(species)

# ============ 游戏API ============
@app.route('/api/game/levels', methods=['GET'])
def get_game_levels():
    """获取游戏关卡"""
    return jsonify({
        "levels": data_store.levels,
        "total": len(data_store.levels)
    })

@app.route('/api/game/questions/<int:level_id>', methods=['GET'])
def get_level_questions(level_id):
    """获取关卡题目"""
    # 模拟题目数据
    questions = [
        {
            "id": 1,
            "question": "以下哪种动物属于灵长类？",
            "options": ["大象", "黑猩猩", "老虎", "海豚"],
            "correct_answer": 1,
            "explanation": "黑猩猩是灵长类动物，其他都不是",
            "points": 10
        },
        {
            "id": 2,
            "question": "大猩猩主要生活在哪个地区？",
            "options": ["南美洲", "非洲", "亚洲", "澳大利亚"],
            "correct_answer": 1,
            "explanation": "大猩猩主要分布在非洲的热带雨林",
            "points": 10
        },
        {
            "id": 3,
            "question": "以下哪种动物与人类亲缘关系最近？",
            "options": ["黑猩猩", "大猩猩", "猩猩", "长臂猿"],
            "correct_answer": 0,
            "explanation": "黑猩猩与人类的基因相似度达到98%以上",
            "points": 15
        }
    ]
    
    return jsonify({
        "level_id": level_id,
        "questions": questions,
        "total_questions": len(questions),
        "total_points": sum(q['points'] for q in questions)
    })

@app.route('/api/game/submit', methods=['POST'])
def submit_answers():
    """提交答案"""
    try:
        data = request.json
        if not data:
            return jsonify({"message": "需要请求数据"}), 400
        
        # 这里可以添加答案验证逻辑
        # 暂时返回模拟结果
        
        return jsonify({
            "message": "答案提交成功",
            "level_id": data.get('level_id'),
            "score": 85,
            "correct_count": 2,
            "total_questions": 3,
            "coins_earned": 25,
            "unlocked_next": True
        }), 200
        
    except Exception as e:
        return jsonify({"message": f"服务器错误: {str(e)}"}), 500

# ============ 工具API ============
@app.route('/api/utils/routes', methods=['GET'])
def list_routes():
    """列出所有路由"""
    routes = []
    for rule in app.url_map.iter_rules():
        if rule.rule.startswith('/api') or rule.rule in ['/', '/home']:
            routes.append({
                "endpoint": rule.endpoint,
                "rule": rule.rule,
                "methods": [m for m in rule.methods if m not in ['OPTIONS', 'HEAD']]
            })
    return jsonify({"routes": sorted(routes, key=lambda x: x['rule'])})

# ============ 错误处理 ============
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Not Found",
        "message": "请求的URL不存在",
        "available_endpoints": [
            "/", "/home", "/api/health", "/api/graph", "/api/species", 
            "/api/auth/login", "/api/auth/register", "/api/utils/routes"
        ]
    }), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({
        "error": "Internal Server Error",
        "message": "服务器内部错误",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }), 500

# ============ 启动服务器 ============
if __name__ == '__main__':
    print("=" * 70)
    print("🍌 香蕉大冒险 - 完整功能后端服务器")
    print("=" * 70)
    print("✅ 功能模块:")
    print("  • 用户认证系统 (注册/登录)")
    print("  • 知识图谱数据")
    print("  • 游戏化学习系统")
    print("  • 物种数据库")
    print()
    print("🌐 访问地址:")
    print("  主页: http://localhost:5000/")
    print("  HTML界面: http://localhost:5000/")
    print("  API健康检查: http://localhost:5000/api/health")
    print("  所有路由: http://localhost:5000/api/utils/routes")
    print()
    print("🔑 测试账号:")
    print("  管理员: admin / admin123 (1000香蕉币)")
    print("  演示用户: demo / demo123 (100香蕉币)")
    print()
    print("=" * 70)
    print("🚀 服务器启动中...")
    print("=" * 70)
    
    # 显示注册的路由
    print("已注册的路由:")
    api_routes = []
    for rule in app.url_map.iter_rules():
        if rule.rule.startswith('/api') or rule.rule in ['/', '/home']:
            methods = [m for m in rule.methods if m not in ['OPTIONS', 'HEAD']]
            api_routes.append(f"  {rule.rule} [{','.join(methods)}]")
    
    for route in sorted(api_routes):
        print(route)
    
    print("=" * 70)
    
    # 启动服务器 - 关键：禁用自动重启
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,           # 调试模式
        use_reloader=False    # 禁用自动重启！
    )