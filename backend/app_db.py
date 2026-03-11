"""
香蕉大冒险 - 带SQLite数据库的完整后端
支持用户注册、登录、数据持久化
"""
import os
import time
import json
import sqlite3
import secrets
import random
from datetime import datetime, timedelta
from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

# 创建Flask应用
app = Flask(__name__)
CORS(app)

# 配置
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-banana-2026')
app.config['DATABASE'] = os.path.join(os.path.dirname(__file__), 'banana_adventure.db')

# ============ 数据库初始化 ============
def init_db():
    """初始化数据库"""
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    
    # 创建用户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            nickname TEXT,
            avatar TEXT DEFAULT 'default.png',
            banana_coins INTEGER DEFAULT 100,
            unlocked_levels TEXT DEFAULT '1',
            achievements TEXT DEFAULT '',
            is_admin BOOLEAN DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT
        )
    ''')
    
    # 创建知识图谱节点表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS graph_nodes (
            id TEXT PRIMARY KEY,
            label TEXT NOT NULL,
            type TEXT NOT NULL,
            description TEXT,
            properties TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT
        )
    ''')
    
    # 创建知识图谱关系表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS graph_edges (
            id TEXT PRIMARY KEY,
            source_id TEXT NOT NULL,
            target_id TEXT NOT NULL,
            label TEXT NOT NULL,
            properties TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT,
            FOREIGN KEY (source_id) REFERENCES graph_nodes (id),
            FOREIGN KEY (target_id) REFERENCES graph_nodes (id)
        )
    ''')
    
    # 创建关卡表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS levels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level_number INTEGER UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            difficulty TEXT DEFAULT 'medium',
            reward_coins INTEGER DEFAULT 100,
            created_at TEXT NOT NULL,
            updated_at TEXT
        )
    ''')
    
    # 创建题目表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level_id INTEGER NOT NULL,
            question_type TEXT NOT NULL,
            question_text TEXT NOT NULL,
            options TEXT,
            correct_answer TEXT NOT NULL,
            explanation TEXT,
            points INTEGER DEFAULT 10,
            created_at TEXT NOT NULL,
            updated_at TEXT,
            FOREIGN KEY (level_id) REFERENCES levels (id)
        )
    ''')
    
    # 创建会话表（存储token）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            token TEXT UNIQUE NOT NULL,
            created_at TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # 用户进度与资产
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_progress (
            user_id TEXT PRIMARY KEY,
            total_answers INTEGER DEFAULT 0,
            correct_answers INTEGER DEFAULT 0,
            last_level_completed INTEGER DEFAULT 0,
            badges TEXT DEFAULT '',
            purchased_avatars TEXT DEFAULT '',
            updated_at TEXT
        )
    ''')
    
    # 检查是否有默认用户
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] == 0:
        # 创建默认用户
        default_users = [
            {
                'id': 'admin-001',
                'username': 'admin',
                'password': 'admin123',
                'email': 'admin@banana.com',
                'nickname': '系统管理员',
                'avatar': 'admin.png',
                'banana_coins': 1000,
                'unlocked_levels': '1,2,3,4,5',
                'achievements': 'first_login,admin_user'
            },
            {
                'id': 'demo-001',
                'username': 'demo',
                'password': 'demo123',
                'email': 'demo@banana.com',
                'nickname': '演示用户',
                'avatar': 'demo.png',
                'banana_coins': 100,
                'unlocked_levels': '1,2',
                'achievements': 'first_login'
            }
        ]
        
        for user in default_users:
            cursor.execute('''
                INSERT INTO users (id, username, password_hash, email, nickname, avatar, 
                                 banana_coins, unlocked_levels, achievements, is_admin, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user['id'],
                user['username'],
                generate_password_hash(user['password']),
                user['email'],
                user['nickname'],
                user['avatar'],
                user['banana_coins'],
                user['unlocked_levels'],
                user['achievements'],
                1 if user['username'] == 'admin' else 0,  # admin为管理员
                datetime.now().isoformat()
            ))
            cursor.execute('''
                INSERT OR IGNORE INTO user_progress (user_id, total_answers, correct_answers, last_level_completed, badges, purchased_avatars, updated_at)
                VALUES (?, 0, 0, 0, ?, '', ?)
            ''', (
                user['id'],
                user.get('achievements', ''),
                datetime.now().isoformat()
            ))
    
    # 检查是否有关卡数据
    cursor.execute('SELECT COUNT(*) FROM levels')
    if cursor.fetchone()[0] == 0:
        # 创建默认关卡
        default_levels = [
            {
                'level_number': 1,
                'title': '灵长类起源',
                'description': '探索灵长类动物的起源与演化历程',
                'difficulty': 'easy',
                'reward_coins': 100
            },
            {
                'level_number': 2,
                'title': '猴类世界',
                'description': '认识世界各地的猴类物种',
                'difficulty': 'medium',
                'reward_coins': 150
            },
            {
                'level_number': 3,
                'title': '猿类探秘',
                'description': '了解大型猿类的生活习性',
                'difficulty': 'medium',
                'reward_coins': 200
            },
            {
                'level_number': 4,
                'title': '人类近亲',
                'description': '研究黑猩猩、大猩猩等人类近亲',
                'difficulty': 'hard',
                'reward_coins': 250
            },
            {
                'level_number': 5,
                'title': '演化之路',
                'description': '追溯从灵长类到人类的演化历程',
                'difficulty': 'expert',
                'reward_coins': 300
            }
        ]
        
        for level in default_levels:
            cursor.execute('''
                INSERT INTO levels (level_number, title, description, difficulty, reward_coins, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                level['level_number'],
                level['title'],
                level['description'],
                level['difficulty'],
                level['reward_coins'],
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
    
    conn.commit()
    conn.close()
    print("[OK] Database initialized")

# 应用启动时初始化数据库
init_db()

# ============ 数据库工具函数 ============
def get_db():
    """获取数据库连接"""
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

def generate_token():
    """生成随机token"""
    return secrets.token_urlsafe(32)

def create_session(user_id):
    """创建用户会话"""
    conn = get_db()
    cursor = conn.cursor()
    
    token = generate_token()
    created_at = datetime.now()
    expires_at = created_at + timedelta(days=7)  # 7天有效期
    
    cursor.execute('''
        INSERT INTO sessions (user_id, token, created_at, expires_at)
        VALUES (?, ?, ?, ?)
    ''', (user_id, token, created_at.isoformat(), expires_at.isoformat()))
    
    conn.commit()
    conn.close()
    
    return token

def verify_token(token):
    """验证token并返回用户ID"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT user_id, expires_at FROM sessions 
        WHERE token = ?
    ''', (token,))
    
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
    
    # 检查是否过期
    expires_at = datetime.fromisoformat(row['expires_at'])
    if datetime.now() > expires_at:
        return None
    
    return row['user_id']

def get_user_by_id(user_id):
    """根据ID获取用户"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
    
    return dict(row)

def get_user_by_username(username):
    """根据用户名获取用户"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
    
    return dict(row)

# 保障用户进度记录存在
def ensure_user_progress(user_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM user_progress WHERE user_id = ?', (user_id,))
    exists = cursor.fetchone()
    if not exists:
        cursor.execute('''
            INSERT INTO user_progress (user_id, total_answers, correct_answers, last_level_completed, badges, purchased_avatars, updated_at)
            VALUES (?, 0, 0, 0, '', '', ?)
        ''', (user_id, datetime.now().isoformat()))
        conn.commit()
    conn.close()

def get_user_progress(user_id):
    ensure_user_progress(user_id)
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM user_progress WHERE user_id = ?', (user_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return {
            'total_answers': 0,
            'correct_answers': 0,
            'last_level_completed': 0,
            'badges': [],
            'purchased_avatars': []
        }
    badges = row['badges'].split(',') if row['badges'] else []
    purchased = row['purchased_avatars'].split(',') if row['purchased_avatars'] else []
    return {
        'total_answers': row['total_answers'],
        'correct_answers': row['correct_answers'],
        'last_level_completed': row['last_level_completed'],
        'badges': badges,
        'purchased_avatars': purchased
    }

def update_progress_after_answer(user_id, is_correct):
    ensure_user_progress(user_id)
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE user_progress
        SET total_answers = total_answers + 1,
            correct_answers = correct_answers + ?,
            updated_at = ?
        WHERE user_id = ?
    ''', (1 if is_correct else 0, datetime.now().isoformat(), user_id))
    conn.commit()
    conn.close()

# ============ API路由 ============

@app.route('/')
def home():
    """首页"""
    return jsonify({
        "message": "Banana Adventure Backend API - SQLite Version",
        "status": "running",
        "version": "2.0.0",
        "database": "SQLite",
        "endpoints": {
            "健康检查": "/api/health",
            "用户注册": "/api/auth/register (POST)",
            "用户登录": "/api/auth/login (POST)",
            "用户信息": "/api/users/profile (GET)",
            "知识图谱": "/api/graph (GET)",
            "物种列表": "/api/species (GET)"
        }
    })

@app.route('/api/health')
def health():
    """健康检查"""
    return jsonify({
        "status": "healthy",
        "service": "banana-adventure-api",
        "database": "SQLite",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

@app.route('/api/auth/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.json
        if not data:
            return jsonify({"message": "缺少请求数据"}), 400
        
        # 验证必需字段
        username = data.get('username', '').strip()
        password = data.get('password', '')
        email = data.get('email', '').strip()
        nickname = data.get('nickname', '').strip() or username
        
        if not username or not password or not email:
            return jsonify({"message": "用户名、密码和邮箱不能为空"}), 400
        
        if len(username) < 3:
            return jsonify({"message": "用户名至少3个字符"}), 400
        
        if len(password) < 6:
            return jsonify({"message": "密码至少6个字符"}), 400
        
        # 检查用户名是否已存在
        if get_user_by_username(username):
            return jsonify({"message": "用户名已存在"}), 409
        
        # 检查邮箱是否已存在
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
        if cursor.fetchone():
            conn.close()
            return jsonify({"message": "邮箱已被注册"}), 409
        
        # 创建新用户
        user_id = f"user-{int(time.time() * 1000)}"
        password_hash = generate_password_hash(password)
        created_at = datetime.now().isoformat()
        
        cursor.execute('''
            INSERT INTO users (id, username, password_hash, email, nickname, 
                             banana_coins, unlocked_levels, achievements, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, username, password_hash, email, nickname, 100, '1', 'first_login', created_at))
        
        conn.commit()
        conn.close()

        ensure_user_progress(user_id)
        
        # 创建会话
        token = create_session(user_id)
        
        # 返回用户信息
        user = get_user_by_id(user_id)
        user_response = {k: v for k, v in user.items() if k != 'password_hash'}
        user_response['unlocked_levels'] = [int(x) for x in user['unlocked_levels'].split(',') if x]
        user_response['achievements'] = user['achievements'].split(',') if user['achievements'] else []
        
        return jsonify({
            "message": "注册成功",
            "user": user_response,
            "token": token
        }), 201
        
    except Exception as e:
        print(f"注册错误: {str(e)}")
        return jsonify({"message": f"注册失败: {str(e)}"}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.json
        if not data:
            return jsonify({"message": "缺少请求数据"}), 400
        
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({"message": "用户名和密码不能为空"}), 400
        
        # 查找用户
        user = get_user_by_username(username)
        if not user:
            return jsonify({"message": "用户名或密码错误"}), 401
        
        # 验证密码
        if not check_password_hash(user['password_hash'], password):
            return jsonify({"message": "用户名或密码错误"}), 401
        
        ensure_user_progress(user['id'])
        
        # 创建会话
        token = create_session(user['id'])
        
        # 返回用户信息
        user_response = {k: v for k, v in user.items() if k != 'password_hash'}
        user_response['unlocked_levels'] = [int(x) for x in user['unlocked_levels'].split(',') if x]
        user_response['achievements'] = user['achievements'].split(',') if user['achievements'] else []
        
        return jsonify({
            "message": "登录成功",
            "user": user_response,
            "token": token
        }), 200
        
    except Exception as e:
        print(f"登录错误: {str(e)}")
        return jsonify({"message": f"登录失败: {str(e)}"}), 500

@app.route('/api/users/profile', methods=['GET', 'PUT'])
def user_profile():
    """获取/更新用户信息"""
    try:
        # 验证token
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"message": "需要登录"}), 401
        
        token = auth_header.split(' ')[1]
        user_id = verify_token(token)
        
        if not user_id:
            return jsonify({"message": "登录已过期，请重新登录"}), 401
        
        # 获取用户信息
        user = get_user_by_id(user_id)
        if not user:
            return jsonify({"message": "用户不存在"}), 404
        
        if request.method == 'GET':
            user_response = {k: v for k, v in user.items() if k != 'password_hash'}
            user_response['unlocked_levels'] = [int(x) for x in user['unlocked_levels'].split(',') if x]
            user_response['achievements'] = user['achievements'].split(',') if user['achievements'] else []
            return jsonify({
                "message": "获取成功",
                "user": user_response
            }), 200
        
        else:  # PUT
            data = request.json
            conn = get_db()
            cursor = conn.cursor()
            
            # 更新允许的字段
            nickname = data.get('nickname', user['nickname'])
            avatar = data.get('avatar', user['avatar'])
            
            cursor.execute('''
                UPDATE users
                SET nickname = ?, avatar = ?, updated_at = ?
                WHERE id = ?
            ''', (nickname, avatar, datetime.now().isoformat(), user_id))
            
            conn.commit()
            conn.close()
            
            user = get_user_by_id(user_id)
            user_response = {k: v for k, v in user.items() if k != 'password_hash'}
            user_response['unlocked_levels'] = [int(x) for x in user['unlocked_levels'].split(',') if x]
            user_response['achievements'] = user['achievements'].split(',') if user['achievements'] else []
            
            return jsonify({
                "message": "更新成功",
                "user": user_response
            }), 200
        
    except Exception as e:
        print(f"用户信息错误: {str(e)}")
        return jsonify({"message": f"操作失败: {str(e)}"}), 500

@app.route('/api/questions/<int:question_id>/answer', methods=['POST'])
def submit_answer(question_id):
    """用户提交答案"""
    try:
        # 验证登录
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"message": "需要登录"}), 401
        
        token = auth_header.split(' ')[1]
        user_id = verify_token(token)
        
        if not user_id:
            return jsonify({"message": "登录已过期"}), 401
        
        data = request.json
        user_answer = data.get('answer', '')
        
        conn = get_db()
        cursor = conn.cursor()
        
        # 获取题目
        cursor.execute('SELECT * FROM questions WHERE id = ?', (question_id,))
        q_row = cursor.fetchone()
        if not q_row:
            conn.close()
            return jsonify({"message": "题目不存在"}), 404
        
        question = dict(q_row)
        is_correct = str(user_answer).strip() == str(question['correct_answer']).strip()
        
        # 更新用户进度
        update_progress_after_answer(user_id, is_correct)
        
        # 返回结果
        points_earned = question['points'] if is_correct else 0
        if is_correct:
            # 加香蕉币
            cursor.execute('''
                UPDATE users
                SET banana_coins = banana_coins + ?
                WHERE id = ?
            ''', (points_earned, user_id))
            conn.commit()
        
        conn.close()
        
        return jsonify({
            "is_correct": is_correct,
            "correct_answer": question['correct_answer'],
            "explanation": question['explanation'] or '',
            "points_earned": points_earned
        }), 200
    
    except Exception as e:
        return jsonify({"message": f"提交失败: {str(e)}"}), 500

@app.route('/api/graph', methods=['GET'])
def get_graph():
    """获取知识图谱数据"""
    try:
        conn = sqlite3.connect(app.config['DATABASE'])
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # 获取所有节点
        cursor.execute('SELECT id, label, type, description, properties FROM graph_nodes')
        nodes_data = cursor.fetchall()
        nodes = []
        for row in nodes_data:
            node = {
                'id': row['id'],
                'label': row['label'],
                'type': row['type'],
                'description': row['description']
            }
            if row['properties']:
                try:
                    node['properties'] = json.loads(row['properties'])
                except:
                    node['properties'] = {}
            nodes.append(node)
        
        # 获取所有边
        cursor.execute('SELECT id, source_id, target_id, label FROM graph_edges')
        edges_data = cursor.fetchall()
        edges = []
        for row in edges_data:
            edge = {
                'id': row['id'],
                'source': row['source_id'],
                'target': row['target_id'],
                'label': row['label']
            }
            edges.append(edge)
        
        conn.close()
        
        return jsonify({
            'nodes': nodes,
            'edges': edges,
            'statistics': {
                'total_nodes': len(nodes),
                'total_edges': len(edges),
                'types': {}
            }
        })
    except Exception as e:
        return jsonify({'message': f'获取知识图谱失败: {str(e)}'}), 500

@app.route('/api/graph/search', methods=['GET'])
def search_graph():
    """按关键词搜索节点"""
    keyword = request.args.get('q', '').strip()
    if not keyword:
        return jsonify({'nodes': [], 'edges': []})
    try:
        conn = get_db()
        cursor = conn.cursor()
        like_kw = f"%{keyword}%"
        cursor.execute('''
            SELECT id, label, type, description, properties
            FROM graph_nodes
            WHERE label LIKE ? OR description LIKE ?
            ORDER BY label
            LIMIT 50
        ''', (like_kw, like_kw))
        nodes = []
        ids = []
        for row in cursor.fetchall():
            node = dict(row)
            ids.append(node['id'])
            if node.get('properties'):
                try:
                    node['properties'] = json.loads(node['properties'])
                except Exception:
                    node['properties'] = {}
            nodes.append(node)
        edges = []
        if ids:
            placeholders = ','.join(['?'] * len(ids))
            cursor.execute(f'SELECT id, source_id, target_id, label FROM graph_edges WHERE source_id IN ({placeholders}) OR target_id IN ({placeholders})', ids + ids)
            edges = [{
                'id': r['id'],
                'source': r['source_id'],
                'target': r['target_id'],
                'label': r['label']
            } for r in cursor.fetchall()]
        conn.close()
        return jsonify({'nodes': nodes, 'edges': edges})
    except Exception as e:
        return jsonify({'message': f'搜索失败: {str(e)}'}), 500

@app.route('/api/graph/nodes/<node_id>', methods=['GET'])
def get_node_detail(node_id):
    """获取节点详情及邻居"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM graph_nodes WHERE id = ?', (node_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return jsonify({'message': '节点不存在'}), 404
        node = dict(row)
        if node.get('properties'):
            try:
                node['properties'] = json.loads(node['properties'])
            except Exception:
                node['properties'] = {}
        cursor.execute('SELECT * FROM graph_edges WHERE source_id = ? OR target_id = ?', (node_id, node_id))
        edges = [dict(e) for e in cursor.fetchall()]
        neighbor_ids = set()
        for e in edges:
            neighbor_ids.add(e['source_id'])
            neighbor_ids.add(e['target_id'])
        neighbor_ids.discard(node_id)
        neighbors = []
        if neighbor_ids:
            placeholders = ','.join(['?'] * len(neighbor_ids))
            cursor.execute(f'SELECT * FROM graph_nodes WHERE id IN ({placeholders})', list(neighbor_ids))
            for n in cursor.fetchall():
                item = dict(n)
                if item.get('properties'):
                    try:
                        item['properties'] = json.loads(item['properties'])
                    except Exception:
                        item['properties'] = {}
                neighbors.append(item)
        conn.close()
        return jsonify({'node': node, 'neighbors': neighbors, 'edges': edges})
    except Exception as e:
        return jsonify({'message': f'获取节点详情失败: {str(e)}'}), 500

@app.route('/api/graph/path', methods=['GET'])
def get_graph_path():
    """查询两个节点的最短路径"""
    source = request.args.get('source')
    target = request.args.get('target')
    if not source or not target:
        return jsonify({'message': '缺少参数 source 或 target'}), 400
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT source_id, target_id, label FROM graph_edges')
        edges = cursor.fetchall()
        graph = {}
        for e in edges:
            graph.setdefault(e['source_id'], []).append({'to': e['target_id'], 'label': e['label']})
            graph.setdefault(e['target_id'], []).append({'to': e['source_id'], 'label': e['label']})
        # BFS
        visited = set()
        queue = [(source, [])]
        path_nodes = []
        found = None
        while queue:
            node_id, path = queue.pop(0)
            if node_id in visited:
                continue
            visited.add(node_id)
            new_path = path + [node_id]
            if node_id == target:
                path_nodes = new_path
                found = path
                break
            for neighbor in graph.get(node_id, []):
                queue.append((neighbor['to'], new_path))
        path_edges = []
        if path_nodes:
            # reconstruct edges along path
            node_pairs = list(zip(path_nodes[:-1], path_nodes[1:]))
            for s, t in node_pairs:
                cursor.execute('SELECT id, source_id, target_id, label FROM graph_edges WHERE (source_id=? AND target_id=?) OR (source_id=? AND target_id=?) LIMIT 1', (s, t, t, s))
                edge_row = cursor.fetchone()
                if edge_row:
                    path_edges.append({
                        'id': edge_row['id'],
                        'source': edge_row['source_id'],
                        'target': edge_row['target_id'],
                        'label': edge_row['label']
                    })
        conn.close()
        return jsonify({'path': path_nodes, 'edges': path_edges, 'found': bool(path_nodes)})
    except Exception as e:
        return jsonify({'message': f'查询路径失败: {str(e)}'}), 500

@app.route('/api/graph/nodes/<node_id>/questions', methods=['GET'])
def generate_node_questions(node_id):
    """基于节点动态生成可作答的题目"""
    try:
        conn = get_db()
        cursor = conn.cursor()

        # 获取节点
        cursor.execute('SELECT id, label, type, description, properties FROM graph_nodes WHERE id = ?', (node_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return jsonify({'message': '节点不存在'}), 404

        node = {
            'id': row['id'],
            'label': row['label'],
            'type': row['type'],
            'description': row['description'] or ''
        }
        props = {}
        if row['properties']:
            try:
                props = json.loads(row['properties'])
            except Exception:
                props = {}
        node['properties'] = props

        # 辅助：可选项构造
        def build_options(correct, pool, size=4):
            uniq = [p for p in pool if p != correct]
            random.shuffle(uniq)
            opts = [correct] + uniq[: max(0, size - 1)]
            random.shuffle(opts)
            return opts

        questions = []

        # Q1: 节点类型
        cursor.execute('SELECT DISTINCT type FROM graph_nodes')
        all_types = [r['type'] for r in cursor.fetchall() if r['type']]
        q1_opts = build_options(node['type'], all_types, size=4)
        questions.append({
            'id': f"{node_id}-type",
            'question_text': '该节点所属的类型是？',
            'options': q1_opts,
            'correct_answer': node['type'],
            'explanation': '节点的 type 字段来自知识图谱的分类标签。'
        })

        # Q2: 关联度数
        cursor.execute('SELECT COUNT(*) FROM graph_edges WHERE source_id = ? OR target_id = ?', (node_id, node_id))
        degree = cursor.fetchone()[0]
        degree_pool = [max(0, degree - 1), degree, degree + 1, degree + 2]
        q2_opts = build_options(str(degree), [str(d) for d in degree_pool], size=4)
        questions.append({
            'id': f"{node_id}-degree",
            'question_text': '该节点当前在图谱中直接关联的关系数量是？',
            'options': q2_opts,
            'correct_answer': str(degree),
            'explanation': '统计 graph_edges 表中以该节点为源或目标的记录数。'
        })

        # Q3: 属性/描述
        property_candidates = []
        if isinstance(props, dict):
            for key in ['status', 'iucn_status', 'distribution', 'region']:
                if key in props and props[key]:
                    property_candidates.append((key, props[key]))
                    break

        if property_candidates:
            key, correct_val = property_candidates[0]
            cursor.execute('SELECT properties FROM graph_nodes WHERE properties IS NOT NULL')
            other_vals = []
            for r in cursor.fetchall():
                try:
                    pdata = json.loads(r['properties']) if isinstance(r['properties'], str) else {}
                    if pdata.get(key) and pdata.get(key) != correct_val:
                        other_vals.append(str(pdata.get(key)))
                except Exception:
                    continue
            q3_opts = build_options(str(correct_val), other_vals, size=4)
            questions.append({
                'id': f"{node_id}-prop",
                'question_text': f'关于该节点，{key} 的正确信息是？',
                'options': q3_opts,
                'correct_answer': str(correct_val),
                'explanation': f'{key} 信息来自节点属性。'
            })
        else:
            # 兜底：根据描述反推名称
            cursor.execute('SELECT label FROM graph_nodes WHERE id != ? LIMIT 10', (node_id,))
            other_labels = [r['label'] for r in cursor.fetchall() if r['label']]
            q3_opts = build_options(node['label'], other_labels, size=4)
            questions.append({
                'id': f"{node_id}-label",
                'question_text': '以下哪个名称与当前描述最匹配？',
                'options': q3_opts,
                'correct_answer': node['label'],
                'explanation': '描述文本与节点名称对应。'
            })

        conn.close()
        return jsonify({
            'node': node,
            'questions': questions
        })
    except Exception as e:
        return jsonify({'message': f'生成题目失败: {str(e)}'}), 500

@app.route('/api/species', methods=['GET'])
def get_species():
    """获取物种列表"""
    return jsonify({
        "species": [
            {"id": 1, "name": "黑猩猩", "family": "人科"},
            {"id": 2, "name": "大猩猩", "family": "人科"},
            {"id": 3, "name": "猩猩", "family": "人科"},
            {"id": 4, "name": "长臂猿", "family": "长臂猿科"},
            {"id": 5, "name": "狐猴", "family": "狐猴科"}
        ]
    })

# ============ 游戏API - 关卡 ============
@app.route('/api/levels', methods=['GET'])
def get_levels():
    """获取所有关卡（公开接口）"""
    try:
        # 验证用户登录（可选）
        auth_header = request.headers.get('Authorization')
        user_unlocked_levels = [1]  # 默认解锁第一关
        
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            user_id = verify_token(token)
            if user_id:
                user = get_user_by_id(user_id)
                if user:
                    user_unlocked_levels = [int(x) for x in user['unlocked_levels'].split(',') if x]
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM levels ORDER BY level_number')
        levels_data = cursor.fetchall()
        conn.close()
        
        levels = []
        for row in levels_data:
            level = dict(row)
            level_num = level['level_number']
            
            # 设置关卡状态
            if level_num in user_unlocked_levels:
                level['status'] = 'unlocked'
            elif level_num == 1 or (level_num - 1) in user_unlocked_levels:
                level['status'] = 'unlocked'
            else:
                level['status'] = 'locked'
            
            levels.append(level)
        
        return jsonify(levels), 200
    
    except Exception as e:
        print(f"获取关卡错误: {str(e)}")
        return jsonify({"message": f"获取关卡失败: {str(e)}"}), 500

@app.route('/api/levels/<int:level_id>', methods=['GET'])
def get_level_detail(level_id):
    """获取关卡详情（含题目）"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        # 获取关卡信息
        cursor.execute('SELECT * FROM levels WHERE id = ?', (level_id,))
        level_row = cursor.fetchone()
        
        if not level_row:
            conn.close()
            return jsonify({"message": "关卡不存在"}), 404
        
        level = dict(level_row)
        
        # 获取关卡题目
        cursor.execute('SELECT * FROM questions WHERE level_id = ? ORDER BY id', (level_id,))
        questions_data = cursor.fetchall()
        conn.close()
        
        questions = []
        for row in questions_data:
            q = dict(row)
            # 解析options字段
            if q['options']:
                try:
                    options_data = json.loads(q['options']) if isinstance(q['options'], str) else q['options']
                    
                    # 根据题型处理不同的数据结构
                    if q['question_type'] == 'fill_blank':
                        # 填空题：options 中存储的是 blank 提示
                        q['blank'] = options_data[0] if isinstance(options_data, list) and len(options_data) > 0 else ""
                        q['options'] = None
                    elif q['question_type'] == 'matching':
                        # 配对题：options 中存储的是 pairs 列表
                        q['pairs'] = options_data
                        q['options'] = None
                    elif q['question_type'] == 'ordering':
                        # 排序题：options 中存储的是 items 列表
                        q['items'] = options_data
                        q['options'] = None
                    else:
                        # 其他题型：options 就是选项列表
                        q['options'] = options_data if isinstance(options_data, list) else [options_data]
                except json.JSONDecodeError:
                    q['options'] = options_data.split('|') if '|' in options_data else []
            
            # 解析 correct_answer 字段
            if q['correct_answer']:
                try:
                    q['correct_answer'] = json.loads(q['correct_answer'])
                except json.JSONDecodeError:
                    pass  # 保持原样
            
            questions.append(q)
        
        level['questions'] = questions
        
        return jsonify(level), 200
    
    except Exception as e:
        print(f"获取关卡详情错误: {str(e)}")
        return jsonify({"message": f"获取失败: {str(e)}"}), 500

@app.route('/api/levels/<int:level_id>/start', methods=['POST'])
def start_level(level_id):
    """开始关卡"""
    try:
        # 验证登录
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"message": "需要登录"}), 401
        
        token = auth_header.split(' ')[1]
        user_id = verify_token(token)
        
        if not user_id:
            return jsonify({"message": "登录已过期"}), 401
        
        return jsonify({"message": "关卡已开始", "level_id": level_id}), 200
    
    except Exception as e:
        return jsonify({"message": f"开始失败: {str(e)}"}), 500

@app.route('/api/levels/<int:level_id>/complete', methods=['POST'])
def complete_level(level_id):
    """完成关卡"""
    try:
        # 验证登录
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"message": "需要登录"}), 401
        
        token = auth_header.split(' ')[1]
        user_id = verify_token(token)
        
        if not user_id:
            return jsonify({"message": "登录已过期"}), 401
        
        # 更新关卡完成情况
        user = get_user_by_id(user_id)
        unlocked = [int(x) for x in user['unlocked_levels'].split(',') if x]
        
        # 计算通过率（模拟）
        progress = get_user_progress(user_id)
        pass_rate = 0
        if progress['total_answers'] > 0:
            pass_rate = round((progress['correct_answers'] / progress['total_answers']) * 100)
        else:
            pass_rate = 100
        
        # 确定是否真实通过（通常需>60%）
        passed = pass_rate >= 60
        
        # 奖励香蕉币和勋章
        reward_coins = 100 if passed else 50
        badge_earned = False
        next_level_unlocked = False
        
        if passed:
            # 更新用户信息
            if level_id not in unlocked:
                unlocked.append(level_id)
            
            # 解锁下一关
            if level_id < 5:
                unlocked.append(level_id + 1)
                next_level_unlocked = True
            
            # 授予勋章
            badge_earned = True
            conn = get_db()
            cursor = conn.cursor()
            badge_id = f"level_{level_id}_complete"
            curr_achievements = user['achievements']
            if badge_id not in curr_achievements:
                new_achievements = (curr_achievements + ',' + badge_id) if curr_achievements else badge_id
                cursor.execute('''
                    UPDATE users
                    SET banana_coins = banana_coins + ?,
                        unlocked_levels = ?,
                        achievements = ?,
                        updated_at = ?
                    WHERE id = ?
                ''', (reward_coins, ','.join(map(str, unlocked)), new_achievements, datetime.now().isoformat(), user_id))
            else:
                cursor.execute('''
                    UPDATE users
                    SET banana_coins = banana_coins + ?,
                        unlocked_levels = ?,
                        updated_at = ?
                    WHERE id = ?
                ''', (reward_coins, ','.join(map(str, unlocked)), datetime.now().isoformat(), user_id))
            
            # 更新进度
            cursor.execute('''
                UPDATE user_progress
                SET last_level_completed = ?,
                    updated_at = ?
                WHERE user_id = ?
            ''', (level_id, datetime.now().isoformat(), user_id))
            
            conn.commit()
            conn.close()
        
        return jsonify({
            "passed": passed,
            "message": "恭喜通过关卡！" if passed else "加油，再试一次！",
            "pass_rate": pass_rate,
            "reward_coins": reward_coins if passed else 0,
            "badge_earned": badge_earned,
            "next_level_unlocked": next_level_unlocked
        }), 200
    
    except Exception as e:
        return jsonify({"message": f"完成失败: {str(e)}"}), 500

# ============ 游戏API - 用户统计 ============
@app.route('/api/users/stats', methods=['GET'])
def get_user_stats():
    """获取用户统计数据"""
    try:
        # 验证登录
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"message": "需要登录"}), 401
        
        token = auth_header.split(' ')[1]
        user_id = verify_token(token)
        
        if not user_id:
            return jsonify({"message": "登录已过期"}), 401
        
        user = get_user_by_id(user_id)
        progress = get_user_progress(user_id)
        
        unlocked_count = len([x for x in user['unlocked_levels'].split(',') if x])
        total = progress['total_answers'] if progress['total_answers'] > 0 else 1
        accuracy = round((progress['correct_answers'] / total * 100)) if total > 0 else 0
        
        return jsonify({
            "banana_coins": user['banana_coins'],
            "levels_completed": max(0, unlocked_count - 1),
            "total_answers": progress['total_answers'],
            "correct_answers": progress['correct_answers'],
            "accuracy_rate": accuracy,
            "badges_earned": len(progress['badges']),
            "user_info": {
                "username": user['username'],
                "nickname": user['nickname'],
                "avatar": user['avatar'],
                "level": 1,
                "exp": 0
            },
            "is_admin": bool(user['is_admin']),
            "level": 1
        }), 200
    
    except Exception as e:
        print(f"获取统计错误: {str(e)}")
        return jsonify({"message": f"获取失败: {str(e)}"}), 500

@app.route('/api/users/badges', methods=['GET'])
def get_user_badges():
    """获取用户勋章"""
    try:
        # 验证登录
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify([]), 401
        
        token = auth_header.split(' ')[1]
        user_id = verify_token(token)
        
        if not user_id:
            return jsonify([]), 401
        
        user = get_user_by_id(user_id)
        progress = get_user_progress(user_id)
        
        # 勋章定义
        all_badges = {
            'first_login': {'id': 'first_login', 'name': '初次见面', 'icon_url': 'first_login.png'},
            'level_1_complete': {'id': 'level_1_complete', 'name': '灵长之旅', 'icon_url': 'level1.png'},
            'level_2_complete': {'id': 'level_2_complete', 'name': '猴类大师', 'icon_url': 'level2.png'},
            'level_3_complete': {'id': 'level_3_complete', 'name': '类人猿专家', 'icon_url': 'level3.png'},
            'level_4_complete': {'id': 'level_4_complete', 'name': '人类知音', 'icon_url': 'level4.png'},
            'level_5_complete': {'id': 'level_5_complete', 'name': '演化大师', 'icon_url': 'level5.png'}
        }
        
        badges = []
        for badge_id in progress['badges']:
            if badge_id in all_badges:
                badges.append(all_badges[badge_id])
        
        return jsonify(badges), 200
    
    except Exception as e:
        return jsonify([]), 500

@app.route('/api/users/purchased-avatars', methods=['GET'])
def get_purchased_avatars():
    """获取已购买头像"""
    try:
        # 验证登录
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify([]), 401
        
        token = auth_header.split(' ')[1]
        user_id = verify_token(token)
        
        if not user_id:
            return jsonify([]), 401
        
        progress = get_user_progress(user_id)
        purchased_ids = progress['purchased_avatars']
        
        avatars = []
        for avatar_id in purchased_ids:
            if avatar_id:
                avatars.append({'id': avatar_id})
        
        return jsonify(avatars), 200
    
    except Exception as e:
        return jsonify([]), 500

@app.route('/api/shop/avatars', methods=['GET'])
def get_shop_avatars():
    """获取商店头像列表"""
    try:
        # 模拟头像商品
        avatars = [
            {'id': 1, 'name': '小猴子', 'image_url': 'monkey1.png', 'price': 100, 'rarity': 'common'},
            {'id': 2, 'name': '聪明猩猩', 'image_url': 'orangutan.png', 'price': 200, 'rarity': 'uncommon'},
            {'id': 3, 'name': '威武大猩猩', 'image_url': 'gorilla.png', 'price': 300, 'rarity': 'rare'},
            {'id': 4, 'name': '神秘黑猩猩', 'image_url': 'chimp.png', 'price': 500, 'rarity': 'epic'},
            {'id': 5, 'name': '传奇人类', 'image_url': 'human.png', 'price': 1000, 'rarity': 'legendary'}
        ]
        return jsonify(avatars), 200
    
    except Exception as e:
        return jsonify([]), 500

@app.route('/api/user/purchase/<int:avatar_id>', methods=['POST'])
def purchase_avatar(avatar_id):
    """购买头像"""
    try:
        # 验证登录
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"message": "需要登录"}), 401
        
        token = auth_header.split(' ')[1]
        user_id = verify_token(token)
        
        if not user_id:
            return jsonify({"message": "登录已过期"}), 401
        
        user = get_user_by_id(user_id)
        progress = get_user_progress(user_id)
        
        # 头像价格定义
        prices = {1: 100, 2: 200, 3: 300, 4: 500, 5: 1000}
        price = prices.get(avatar_id, 100)
        
        # 检查香蕉币
        if user['banana_coins'] < price:
            return jsonify({"message": "香蕉币不足"}), 400
        
        # 检查是否已拥有
        if avatar_id in progress['purchased_avatars']:
            return jsonify({"message": "已拥有该头像"}), 400
        
        # 更新购买记录和香蕉币
        new_purchased = progress['purchased_avatars'] + [avatar_id]
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users
            SET banana_coins = banana_coins - ?
            WHERE id = ?
        ''', (price, user_id))
        
        cursor.execute('''
            UPDATE user_progress
            SET purchased_avatars = ?
            WHERE user_id = ?
        ''', (','.join(map(str, new_purchased)), user_id))
        
        conn.commit()
        conn.close()
        
        return jsonify({"message": "购买成功", "avatar_id": avatar_id}), 200
    
    except Exception as e:
        return jsonify({"message": f"购买失败: {str(e)}"}), 500

# ============ 管理员认证中间件 ============
def require_admin(f):
    """管理员权限验证装饰器"""
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"message": "需要登录"}), 401
        
        token = auth_header.split(' ')[1]
        user_id = verify_token(token)
        
        if not user_id:
            return jsonify({"message": "登录已过期"}), 401
        
        # 检查是否为管理员
        user = get_user_by_id(user_id)
        if not user or not user.get('is_admin'):
            return jsonify({"message": "需要管理员权限"}), 403
        
        request.admin_id = user_id
        return f(*args, **kwargs)
    
    decorated_function.__name__ = f.__name__
    return decorated_function

# ============ 管理员API - 知识图谱管理 ============
@app.route('/api/admin/graph/nodes', methods=['GET', 'POST'])
@require_admin
def manage_graph_nodes():
    """获取或创建知识图谱节点"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        if request.method == 'GET':
            # 获取所有节点
            cursor.execute('SELECT * FROM graph_nodes ORDER BY created_at DESC')
            nodes = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return jsonify({"nodes": nodes}), 200
        
        else:  # POST
            data = request.json
            node_id = data.get('id') or f"node-{int(time.time() * 1000)}"
            
            cursor.execute('''
                INSERT OR REPLACE INTO graph_nodes (id, label, type, description, properties, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                node_id,
                data.get('label'),
                data.get('type'),
                data.get('description'),
                data.get('properties', '{}'),
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
            conn.commit()
            conn.close()
            
            return jsonify({"message": "节点创建/更新成功", "id": node_id}), 201
    
    except Exception as e:
        return jsonify({"message": f"操作失败: {str(e)}"}), 500

@app.route('/api/admin/graph/nodes/<node_id>', methods=['DELETE'])
@require_admin
def delete_graph_node(node_id):
    """删除知识图谱节点"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        # 删除相关的边
        cursor.execute('DELETE FROM graph_edges WHERE source_id = ? OR target_id = ?', (node_id, node_id))
        # 删除节点
        cursor.execute('DELETE FROM graph_nodes WHERE id = ?', (node_id,))
        
        conn.commit()
        conn.close()
        
        return jsonify({"message": "节点删除成功"}), 200
    
    except Exception as e:
        return jsonify({"message": f"删除失败: {str(e)}"}), 500

@app.route('/api/admin/graph/edges', methods=['GET', 'POST'])
@require_admin
def manage_graph_edges():
    """获取或创建知识图谱关系"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        if request.method == 'GET':
            # 获取所有关系
            cursor.execute('SELECT * FROM graph_edges ORDER BY created_at DESC')
            edges = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return jsonify({"edges": edges}), 200
        
        else:  # POST
            data = request.json
            edge_id = data.get('id') or f"edge-{int(time.time() * 1000)}"
            
            cursor.execute('''
                INSERT OR REPLACE INTO graph_edges (id, source_id, target_id, label, properties, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                edge_id,
                data.get('source_id'),
                data.get('target_id'),
                data.get('label'),
                data.get('properties', '{}'),
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
            conn.commit()
            conn.close()
            
            return jsonify({"message": "关系创建/更新成功", "id": edge_id}), 201
    
    except Exception as e:
        return jsonify({"message": f"操作失败: {str(e)}"}), 500

@app.route('/api/admin/graph/edges/<edge_id>', methods=['DELETE'])
@require_admin
def delete_graph_edge(edge_id):
    """删除知识图谱关系"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM graph_edges WHERE id = ?', (edge_id,))
        conn.commit()
        conn.close()
        
        return jsonify({"message": "关系删除成功"}), 200
    
    except Exception as e:
        return jsonify({"message": f"删除失败: {str(e)}"}), 500

# ============ 管理员API - 关卡管理 ============
@app.route('/api/admin/levels', methods=['GET', 'POST'])
@require_admin
def manage_levels():
    """获取或创建关卡"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        if request.method == 'GET':
            cursor.execute('SELECT * FROM levels ORDER BY level_number')
            levels = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return jsonify({"levels": levels}), 200
        
        else:  # POST
            data = request.json
            cursor.execute('''
                INSERT INTO levels (level_number, title, description, difficulty, reward_coins, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                data.get('level_number'),
                data.get('title'),
                data.get('description'),
                data.get('difficulty', 'medium'),
                data.get('reward_coins', 100),
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
            conn.commit()
            level_id = cursor.lastrowid
            conn.close()
            
            return jsonify({"message": "关卡创建成功", "id": level_id}), 201
    
    except Exception as e:
        return jsonify({"message": f"操作失败: {str(e)}"}), 500

@app.route('/api/admin/levels/<int:level_id>', methods=['PUT', 'DELETE'])
@require_admin
def manage_level_item(level_id):
    """更新或删除指定关卡"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        if request.method == 'PUT':
            data = request.json
            cursor.execute('''
                UPDATE levels 
                SET title = ?, description = ?, difficulty = ?, reward_coins = ?, updated_at = ?
                WHERE id = ?
            ''', (
                data.get('title'),
                data.get('description'),
                data.get('difficulty'),
                data.get('reward_coins'),
                datetime.now().isoformat(),
                level_id
            ))
            conn.commit()
            conn.close()
            return jsonify({"message": "关卡更新成功"}), 200
        
        else:  # DELETE
            cursor.execute('DELETE FROM questions WHERE level_id = ?', (level_id,))
            cursor.execute('DELETE FROM levels WHERE id = ?', (level_id,))
            conn.commit()
            conn.close()
            return jsonify({"message": "关卡删除成功"}), 200
    
    except Exception as e:
        return jsonify({"message": f"操作失败: {str(e)}"}), 500

# ============ 管理员API - 题目管理 ============
@app.route('/api/admin/questions', methods=['GET', 'POST'])
@require_admin
def manage_questions():
    """获取或创建题目"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        if request.method == 'GET':
            level_id = request.args.get('level_id')
            if level_id:
                cursor.execute('SELECT * FROM questions WHERE level_id = ? ORDER BY created_at', (level_id,))
            else:
                cursor.execute('SELECT * FROM questions ORDER BY created_at DESC')
            
            questions = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return jsonify({"questions": questions}), 200
        
        else:  # POST
            data = request.json
            cursor.execute('''
                INSERT INTO questions (level_id, question_type, question_text, options, correct_answer, explanation, points, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data.get('level_id'),
                data.get('question_type'),
                data.get('question_text'),
                data.get('options'),
                data.get('correct_answer'),
                data.get('explanation'),
                data.get('points', 10),
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
            conn.commit()
            question_id = cursor.lastrowid
            conn.close()
            
            return jsonify({"message": "题目创建成功", "id": question_id}), 201
    
    except Exception as e:
        return jsonify({"message": f"操作失败: {str(e)}"}), 500

@app.route('/api/admin/questions/<int:question_id>', methods=['PUT', 'DELETE'])
@require_admin
def manage_question_item(question_id):
    """更新或删除指定题目"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        if request.method == 'PUT':
            data = request.json
            cursor.execute('''
                UPDATE questions 
                SET question_text = ?, options = ?, correct_answer = ?, explanation = ?, points = ?, updated_at = ?
                WHERE id = ?
            ''', (
                data.get('question_text'),
                data.get('options'),
                data.get('correct_answer'),
                data.get('explanation'),
                data.get('points'),
                datetime.now().isoformat(),
                question_id
            ))
            conn.commit()
            conn.close()
            return jsonify({"message": "题目更新成功"}), 200
        
        else:  # DELETE
            cursor.execute('DELETE FROM questions WHERE id = ?', (question_id,))
            conn.commit()
            conn.close()
            return jsonify({"message": "题目删除成功"}), 200
    
    except Exception as e:
        return jsonify({"message": f"操作失败: {str(e)}"}), 500

# ===== 用户管理 =====
@app.route('/api/admin/users', methods=['GET'])
@require_admin
def get_users():
    """获取所有用户列表"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, username, email, banana_coins, level, exp, is_admin, created_at, updated_at 
            FROM users 
            ORDER BY created_at DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        
        # 转换为字典列表
        users = [dict(row) for row in rows]
        
        return jsonify({
            "users": users
        }), 200
    
    except Exception as e:
        return jsonify({"message": f"操作失败: {str(e)}"}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    
    print("=" * 70)
    print("Banana Adventure - SQLite Backend Server")
    print("=" * 70)
    print(f"URL: http://localhost:{port}")
    print(f"Health Check: http://localhost:{port}/api/health")
    print(f"Database: {app.config['DATABASE']}")
    print("=" * 70)
    print("Default Test Accounts:")
    print("  Admin: admin / admin123")
    print("  Demo: demo / demo123")
    print("=" * 70)
    
    app.run(host='0.0.0.0', port=port, debug=True)
