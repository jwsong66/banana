"""
🍌 香蕉大冒险 - 完整游戏化学习系统
支持用户管理、关卡系统、题目系统、成长激励、知识图谱探索
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import sqlite3
import secrets
import json
import os

app = Flask(__name__)
CORS(app)

# 配置
DATABASE = 'banana_adventure_game.db'
SECRET_KEY = secrets.token_hex(32)

# ==================== 数据库初始化 ====================

def init_db():
    """初始化数据库，创建所有必要的表"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # 1. 用户表 - 扩展字段
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            nickname TEXT,
            avatar TEXT DEFAULT 'default_monkey.png',
            banana_coins INTEGER DEFAULT 0,
            level INTEGER DEFAULT 1,
            exp INTEGER DEFAULT 0,
            unlocked_levels TEXT DEFAULT '[]',
            badges TEXT DEFAULT '[]',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    ''')
    
    # 2. 会话表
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
    
    # 3. 关卡表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS levels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level_number INTEGER UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            theme TEXT,
            difficulty TEXT DEFAULT 'easy',
            unlock_requirement TEXT,
            reward_coins INTEGER DEFAULT 100,
            badge_id INTEGER,
            is_active BOOLEAN DEFAULT 1,
            created_at TEXT NOT NULL
        )
    ''')
    
    # 4. 题目表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level_id INTEGER NOT NULL,
            question_type TEXT NOT NULL,
            question_text TEXT NOT NULL,
            options TEXT,
            correct_answer TEXT NOT NULL,
            explanation TEXT,
            media_url TEXT,
            media_type TEXT,
            points INTEGER DEFAULT 10,
            difficulty TEXT DEFAULT 'medium',
            order_index INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            created_at TEXT NOT NULL,
            FOREIGN KEY (level_id) REFERENCES levels (id)
        )
    ''')
    
    # 5. 勋章表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS badges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            icon_url TEXT,
            requirement TEXT,
            rarity TEXT DEFAULT 'common',
            created_at TEXT NOT NULL
        )
    ''')
    
    # 6. 头像商店表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS avatars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            image_url TEXT NOT NULL,
            price INTEGER DEFAULT 0,
            rarity TEXT DEFAULT 'common',
            is_available BOOLEAN DEFAULT 1,
            created_at TEXT NOT NULL
        )
    ''')
    
    # 7. 用户答题记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            question_id INTEGER NOT NULL,
            level_id INTEGER NOT NULL,
            user_answer TEXT NOT NULL,
            is_correct BOOLEAN NOT NULL,
            points_earned INTEGER DEFAULT 0,
            time_spent INTEGER,
            answered_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (question_id) REFERENCES questions (id),
            FOREIGN KEY (level_id) REFERENCES levels (id)
        )
    ''')
    
    # 8. 用户关卡进度表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_level_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            level_id INTEGER NOT NULL,
            status TEXT DEFAULT 'locked',
            score INTEGER DEFAULT 0,
            total_questions INTEGER DEFAULT 0,
            correct_answers INTEGER DEFAULT 0,
            started_at TEXT,
            completed_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (level_id) REFERENCES levels (id),
            UNIQUE(user_id, level_id)
        )
    ''')
    
    # 9. 用户勋章关联表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_badges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            badge_id INTEGER NOT NULL,
            earned_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (badge_id) REFERENCES badges (id),
            UNIQUE(user_id, badge_id)
        )
    ''')
    
    # 10. 用户购买记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            item_type TEXT NOT NULL,
            item_id INTEGER NOT NULL,
            price INTEGER NOT NULL,
            purchased_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    
    # 初始化默认数据
    init_default_data(conn)
    
    conn.close()
    print("✅ 数据库初始化完成")

def init_default_data(conn):
    """初始化默认数据：关卡、勋章、头像、测试题目"""
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    
    # 检查是否已有数据
    cursor.execute("SELECT COUNT(*) FROM levels")
    if cursor.fetchone()[0] > 0:
        return
    
    # 1. 初始化5大关卡
    levels_data = [
        (1, "🌟 灵长类起源", "探索灵长类动物的起源与演化", "evolution", "easy", "none", 100, 1),
        (2, "🐵 猴类王国", "了解各种猴类的特征与习性", "species", "medium", "level_1", 150, 2),
        (3, "🦍 猿类家族", "认识大猿和小猿的区别", "classification", "medium", "level_2", 200, 3),
        (4, "🧬 人类演化", "追溯人类演化的历史轨迹", "human_evolution", "hard", "level_3", 300, 4),
        (5, "🏆 知识守护者", "综合挑战，成为真正的守护者", "final", "expert", "level_4", 500, 5),
    ]
    
    for level_num, title, desc, theme, diff, unlock, reward, badge_id in levels_data:
        cursor.execute('''
            INSERT INTO levels (level_number, title, description, theme, difficulty, 
                              unlock_requirement, reward_coins, badge_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (level_num, title, desc, theme, diff, unlock, reward, badge_id, now))
    
    # 2. 初始化勋章
    badges_data = [
        ("起源探索者", "完成第一关：灵长类起源", "badge_origin.png", "complete_level_1", "bronze"),
        ("猴类专家", "完成第二关:猴类王国", "badge_monkey.png", "complete_level_2", "silver"),
        ("猿类学者", "完成第三关：猿类家族", "badge_ape.png", "complete_level_3", "silver"),
        ("演化大师", "完成第四关：人类演化", "badge_evolution.png", "complete_level_4", "gold"),
        ("知识守护者", "完成第五关：终极挑战", "badge_guardian.png", "complete_level_5", "diamond"),
    ]
    
    for name, desc, icon, req, rarity in badges_data:
        cursor.execute('''
            INSERT INTO badges (name, description, icon_url, requirement, rarity, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, desc, icon, req, rarity, now))
    
    # 3. 初始化头像商店
    avatars_data = [
        ("小猴子", "default_monkey.png", 0, "common"),
        ("黑猩猩", "chimp.png", 50, "common"),
        ("大猩猩", "gorilla.png", 100, "uncommon"),
        ("红毛猩猩", "orangutan.png", 100, "uncommon"),
        ("长臂猿", "gibbon.png", 150, "rare"),
        ("狐猴", "lemur.png", 150, "rare"),
        ("金丝猴", "golden_monkey.png", 200, "epic"),
        ("山魈", "mandrill.png", 200, "epic"),
        ("人类祖先", "ancestor.png", 500, "legendary"),
        ("知识守护者", "guardian.png", 1000, "legendary"),
    ]
    
    for name, img, price, rarity in avatars_data:
        cursor.execute('''
            INSERT INTO avatars (name, image_url, price, rarity, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, img, price, rarity, now))
    
    # 4. 初始化第一关的示例题目
    questions_data = [
        {
            "level_id": 1,
            "type": "choice",
            "text": "灵长类动物最早出现在什么时代？",
            "options": json.dumps(["白垩纪晚期", "侏罗纪中期", "三叠纪早期", "新生代早期"]),
            "answer": "白垩纪晚期",
            "explanation": "灵长类动物最早出现在白垩纪晚期，距今约6500万年前。",
            "points": 10
        },
        {
            "level_id": 1,
            "type": "choice",
            "text": "灵长类动物的主要特征是什么？",
            "options": json.dumps(["具有对生拇指", "四肢退化", "视觉退化", "嗅觉发达"]),
            "answer": "具有对生拇指",
            "explanation": "灵长类动物的重要特征是具有对生拇指，使它们能够抓握物体。",
            "points": 10
        },
        {
            "level_id": 1,
            "type": "choice",
            "text": "以下哪种动物不属于灵长类？",
            "options": json.dumps(["狐猴", "树懒", "狨猴", "黑猩猩"]),
            "answer": "树懒",
            "explanation": "树懒属于贫齿目，不属于灵长类动物。",
            "points": 15
        },
        {
            "level_id": 1,
            "type": "drag",
            "text": "请按演化顺序排列以下灵长类分支：",
            "options": json.dumps(["原猴类", "阔鼻猴", "狭鼻猴", "类人猿"]),
            "answer": json.dumps(["原猴类", "阔鼻猴", "狭鼻猴", "类人猿"]),
            "explanation": "灵长类演化顺序：原猴类 → 阔鼻猴 → 狭鼻猴 → 类人猿",
            "points": 20
        },
        {
            "level_id": 1,
            "type": "video",
            "text": "观看视频：灵长类动物的起源与演化",
            "options": json.dumps([]),
            "answer": "watched",
            "explanation": "了解灵长类从树栖小型哺乳动物演化而来的历程。",
            "points": 5,
            "media_url": "/media/videos/primate_origin.mp4",
            "media_type": "video"
        },
    ]
    
    for q in questions_data:
        cursor.execute('''
            INSERT INTO questions (level_id, question_type, question_text, options, 
                                 correct_answer, explanation, points, media_url, media_type, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (q["level_id"], q["type"], q["text"], q["options"], q["answer"], 
              q["explanation"], q["points"], q.get("media_url"), q.get("media_type"), now))
    
    # 5. 创建测试用户
    user_id = secrets.token_urlsafe(16)
    cursor.execute('''
        INSERT INTO users (id, username, password_hash, email, nickname, 
                          banana_coins, unlocked_levels, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, 'admin', generate_password_hash('admin123'), 'admin@banana.com', 
          '管理猴', 1000, json.dumps([1]), now, now))
    
    # 初始化admin的第一关进度
    cursor.execute('''
        INSERT INTO user_level_progress (user_id, level_id, status)
        VALUES (?, 1, 'unlocked')
    ''', (user_id,))
    
    conn.commit()
    print("✅ 默认数据初始化完成")

# ==================== 数据库工具函数 ====================

def get_db():
    """获取数据库连接"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def generate_token():
    """生成随机令牌"""
    return secrets.token_urlsafe(32)

def create_session(user_id):
    """创建用户会话"""
    conn = get_db()
    cursor = conn.cursor()
    token = generate_token()
    created_at = datetime.now()
    expires_at = created_at + timedelta(days=7)
    
    cursor.execute('''
        INSERT INTO sessions (user_id, token, created_at, expires_at)
        VALUES (?, ?, ?, ?)
    ''', (user_id, token, created_at.isoformat(), expires_at.isoformat()))
    
    conn.commit()
    conn.close()
    return token

def verify_token(token):
    """验证令牌并返回用户ID"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT user_id, expires_at FROM sessions WHERE token = ?
    ''', (token,))
    
    result = cursor.fetchone()
    conn.close()
    
    if not result:
        return None
    
    expires_at = datetime.fromisoformat(result['expires_at'])
    if expires_at < datetime.now():
        return None
    
    return result['user_id']

def get_current_user(request):
    """从请求头获取当前用户"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None
    
    token = auth_header.split(' ')[1]
    return verify_token(token)

# ==================== 用户认证API ====================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    email = data.get('email', '').strip()
    nickname = data.get('nickname', username).strip()
    
    # 验证
    if len(username) < 3:
        return jsonify({'error': '用户名至少3个字符'}), 400
    if len(password) < 6:
        return jsonify({'error': '密码至少6个字符'}), 400
    if '@' not in email:
        return jsonify({'error': '邮箱格式不正确'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    # 检查用户名是否存在
    cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
    if cursor.fetchone():
        conn.close()
        return jsonify({'error': '用户名已存在'}), 400
    
    # 检查邮箱是否存在
    cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
    if cursor.fetchone():
        conn.close()
        return jsonify({'error': '邮箱已被注册'}), 400
    
    # 创建用户
    user_id = secrets.token_urlsafe(16)
    password_hash = generate_password_hash(password)
    now = datetime.now().isoformat()
    
    cursor.execute('''
        INSERT INTO users (id, username, password_hash, email, nickname, 
                          unlocked_levels, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, username, password_hash, email, nickname, json.dumps([1]), now, now))
    
    # 初始化第一关为解锁状态
    cursor.execute('''
        INSERT INTO user_level_progress (user_id, level_id, status)
        VALUES (?, 1, 'unlocked')
    ''', (user_id,))
    
    conn.commit()
    conn.close()
    
    # 创建会话
    token = create_session(user_id)
    
    return jsonify({
        'message': '注册成功',
        'token': token,
        'user_info': {
            'id': user_id,
            'username': username,
            'nickname': nickname,
            'email': email,
            'avatar': 'default_monkey.png',
            'banana_coins': 0,
            'level': 1
        }
    }), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    
    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    conn.close()
    
    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({'error': '用户名或密码错误'}), 401
    
    # 创建会话
    token = create_session(user['id'])
    
    return jsonify({
        'message': '登录成功',
        'token': token,
        'user_info': {
            'id': user['id'],
            'username': user['username'],
            'nickname': user['nickname'],
            'email': user['email'],
            'avatar': user['avatar'],
            'banana_coins': user['banana_coins'],
            'level': user['level'],
            'exp': user['exp'],
            'unlocked_levels': json.loads(user['unlocked_levels']),
            'badges': json.loads(user['badges'])
        }
    }), 200

# ==================== 用户管理API ====================

@app.route('/api/users/profile', methods=['GET'])
def get_profile():
    """获取用户信息"""
    user_id = get_current_user(request)
    if not user_id:
        return jsonify({'error': '未授权'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify({
        'id': user['id'],
        'username': user['username'],
        'nickname': user['nickname'],
        'email': user['email'],
        'avatar': user['avatar'],
        'banana_coins': user['banana_coins'],
        'level': user['level'],
        'exp': user['exp'],
        'unlocked_levels': json.loads(user['unlocked_levels']),
        'badges': json.loads(user['badges'])
    }), 200

@app.route('/api/users/profile', methods=['PUT'])
def update_profile():
    """更新用户信息"""
    user_id = get_current_user(request)
    if not user_id:
        return jsonify({'error': '未授权'}), 401
    
    data = request.get_json()
    nickname = data.get('nickname', '').strip()
    avatar = data.get('avatar', '').strip()
    
    conn = get_db()
    cursor = conn.cursor()
    
    updates = []
    params = []
    
    if nickname:
        updates.append('nickname = ?')
        params.append(nickname)
    
    if avatar:
        updates.append('avatar = ?')
        params.append(avatar)
    
    if updates:
        updates.append('updated_at = ?')
        params.append(datetime.now().isoformat())
        params.append(user_id)
        
        sql = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(sql, params)
        conn.commit()
    
    conn.close()
    
    return jsonify({'message': '更新成功'}), 200

# ==================== 关卡系统API ====================

@app.route('/api/levels', methods=['GET'])
def get_levels():
    """获取所有关卡列表"""
    user_id = get_current_user(request)
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM levels WHERE is_active = 1 ORDER BY level_number')
    levels = cursor.fetchall()
    
    result = []
    for level in levels:
        level_data = {
            'id': level['id'],
            'level_number': level['level_number'],
            'title': level['title'],
            'description': level['description'],
            'theme': level['theme'],
            'difficulty': level['difficulty'],
            'reward_coins': level['reward_coins'],
            'status': 'locked'
        }
        
        # 如果用户已登录，查询关卡状态
        if user_id:
            cursor.execute('''
                SELECT status, score, correct_answers, total_questions 
                FROM user_level_progress 
                WHERE user_id = ? AND level_id = ?
            ''', (user_id, level['id']))
            progress = cursor.fetchone()
            
            if progress:
                level_data['status'] = progress['status']
                level_data['score'] = progress['score']
                level_data['progress'] = {
                    'correct': progress['correct_answers'],
                    'total': progress['total_questions']
                }
        
        result.append(level_data)
    
    conn.close()
    return jsonify(result), 200

@app.route('/api/levels/<int:level_id>', methods=['GET'])
def get_level_detail(level_id):
    """获取关卡详情"""
    user_id = get_current_user(request)
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM levels WHERE id = ?', (level_id,))
    level = cursor.fetchone()
    
    if not level:
        conn.close()
        return jsonify({'error': '关卡不存在'}), 404
    
    # 获取题目列表（不包含答案）
    cursor.execute('''
        SELECT id, question_type, question_text, options, explanation,
               points, difficulty, media_url, media_type, order_index
        FROM questions 
        WHERE level_id = ? AND is_active = 1 
        ORDER BY order_index, id
    ''', (level_id,))
    questions = cursor.fetchall()
    
    questions_data = []
    for q in questions:
        questions_data.append({
            'id': q['id'],
            'type': q['question_type'],
            'text': q['question_text'],
            'options': json.loads(q['options']) if q['options'] else [],
            'points': q['points'],
            'difficulty': q['difficulty'],
            'media_url': q['media_url'],
            'media_type': q['media_type']
        })
    
    level_data = {
        'id': level['id'],
        'level_number': level['level_number'],
        'title': level['title'],
        'description': level['description'],
        'theme': level['theme'],
        'difficulty': level['difficulty'],
        'reward_coins': level['reward_coins'],
        'questions': questions_data,
        'total_questions': len(questions_data)
    }
    
    # 如果用户已登录，返回进度信息
    if user_id:
        cursor.execute('''
            SELECT status, score, correct_answers, total_questions, started_at, completed_at
            FROM user_level_progress 
            WHERE user_id = ? AND level_id = ?
        ''', (user_id, level_id))
        progress = cursor.fetchone()
        
        if progress:
            level_data['user_progress'] = {
                'status': progress['status'],
                'score': progress['score'],
                'correct_answers': progress['correct_answers'],
                'total_questions': progress['total_questions'],
                'started_at': progress['started_at'],
                'completed_at': progress['completed_at']
            }
    
    conn.close()
    return jsonify(level_data), 200

# ==================== 答题系统API ====================

@app.route('/api/levels/<int:level_id>/start', methods=['POST'])
def start_level(level_id):
    """开始关卡"""
    user_id = get_current_user(request)
    if not user_id:
        return jsonify({'error': '未授权'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    
    # 检查关卡是否存在
    cursor.execute('SELECT * FROM levels WHERE id = ?', (level_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'error': '关卡不存在'}), 404
    
    # 检查或创建进度记录
    cursor.execute('''
        SELECT status FROM user_level_progress 
        WHERE user_id = ? AND level_id = ?
    ''', (user_id, level_id))
    
    progress = cursor.fetchone()
    
    if not progress:
        # 创建新的进度记录
        cursor.execute('''
            INSERT INTO user_level_progress (user_id, level_id, status, started_at)
            VALUES (?, ?, 'in_progress', ?)
        ''', (user_id, level_id, datetime.now().isoformat()))
    elif progress['status'] == 'locked':
        conn.close()
        return jsonify({'error': '关卡未解锁'}), 403
    elif progress['status'] != 'completed':
        # 更新为进行中
        cursor.execute('''
            UPDATE user_level_progress 
            SET status = 'in_progress', started_at = ?
            WHERE user_id = ? AND level_id = ?
        ''', (datetime.now().isoformat(), user_id, level_id))
    
    conn.commit()
    conn.close()
    
    return jsonify({'message': '关卡已开始', 'status': 'in_progress'}), 200

@app.route('/api/questions/<int:question_id>/answer', methods=['POST'])
def submit_answer(question_id):
    """提交答案"""
    user_id = get_current_user(request)
    if not user_id:
        return jsonify({'error': '未授权'}), 401
    
    data = request.get_json()
    user_answer = data.get('answer', '')
    time_spent = data.get('time_spent', 0)
    
    conn = get_db()
    cursor = conn.cursor()
    
    # 获取题目信息
    cursor.execute('''
        SELECT id, level_id, question_type, correct_answer, explanation, points
        FROM questions WHERE id = ?
    ''', (question_id,))
    question = cursor.fetchone()
    
    if not question:
        conn.close()
        return jsonify({'error': '题目不存在'}), 404
    
    # 判断答案
    is_correct = False
    if question['question_type'] == 'choice':
        is_correct = (user_answer == question['correct_answer'])
    elif question['question_type'] == 'drag':
        is_correct = (json.loads(user_answer) == json.loads(question['correct_answer']))
    elif question['question_type'] in ['video', 'audio']:
        is_correct = True  # 视频/音频题只要观看即可
    
    points_earned = question['points'] if is_correct else 0
    
    # 记录答题
    cursor.execute('''
        INSERT INTO user_answers (user_id, question_id, level_id, user_answer, 
                                 is_correct, points_earned, time_spent, answered_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, question_id, question['level_id'], user_answer, 
          is_correct, points_earned, time_spent, datetime.now().isoformat()))
    
    # 更新用户积分
    if is_correct:
        cursor.execute('''
            UPDATE users 
            SET banana_coins = banana_coins + ?, 
                exp = exp + ?,
                updated_at = ?
            WHERE id = ?
        ''', (points_earned, points_earned, datetime.now().isoformat(), user_id))
    
    # 更新关卡进度
    cursor.execute('''
        UPDATE user_level_progress 
        SET total_questions = total_questions + 1,
            correct_answers = correct_answers + ?,
            score = score + ?
        WHERE user_id = ? AND level_id = ?
    ''', (1 if is_correct else 0, points_earned, user_id, question['level_id']))
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'is_correct': is_correct,
        'points_earned': points_earned,
        'explanation': question['explanation'],
        'correct_answer': question['correct_answer'] if not is_correct else None
    }), 200

@app.route('/api/levels/<int:level_id>/complete', methods=['POST'])
def complete_level(level_id):
    """完成关卡"""
    user_id = get_current_user(request)
    if not user_id:
        return jsonify({'error': '未授权'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    
    # 获取关卡信息
    cursor.execute('SELECT * FROM levels WHERE id = ?', (level_id,))
    level = cursor.fetchone()
    
    if not level:
        conn.close()
        return jsonify({'error': '关卡不存在'}), 404
    
    # 获取用户进度
    cursor.execute('''
        SELECT correct_answers, total_questions 
        FROM user_level_progress 
        WHERE user_id = ? AND level_id = ?
    ''', (user_id, level_id))
    progress = cursor.fetchone()
    
    if not progress:
        conn.close()
        return jsonify({'error': '未开始此关卡'}), 400
    
    # 计算完成度（至少答对60%才算通过）
    pass_rate = progress['correct_answers'] / max(progress['total_questions'], 1)
    
    if pass_rate < 0.6:
        conn.close()
        return jsonify({
            'passed': False,
            'message': '需要至少答对60%才能通过关卡',
            'pass_rate': round(pass_rate * 100, 1)
        }), 200
    
    # 更新关卡状态为已完成
    cursor.execute('''
        UPDATE user_level_progress 
        SET status = 'completed', completed_at = ?
        WHERE user_id = ? AND level_id = ?
    ''', (datetime.now().isoformat(), user_id, level_id))
    
    # 发放奖励
    cursor.execute('''
        UPDATE users 
        SET banana_coins = banana_coins + ?
        WHERE id = ?
    ''', (level['reward_coins'], user_id))
    
    # 解锁下一关
    next_level_number = level['level_number'] + 1
    cursor.execute('SELECT id FROM levels WHERE level_number = ?', (next_level_number,))
    next_level = cursor.fetchone()
    
    if next_level:
        cursor.execute('''
            INSERT OR IGNORE INTO user_level_progress (user_id, level_id, status)
            VALUES (?, ?, 'unlocked')
        ''', (user_id, next_level['id']))
        
        # 更新用户的解锁关卡列表
        cursor.execute('SELECT unlocked_levels FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        unlocked = json.loads(user['unlocked_levels'])
        if next_level_number not in unlocked:
            unlocked.append(next_level_number)
            cursor.execute('''
                UPDATE users SET unlocked_levels = ? WHERE id = ?
            ''', (json.dumps(unlocked), user_id))
    
    # 发放勋章
    if level['badge_id']:
        cursor.execute('''
            INSERT OR IGNORE INTO user_badges (user_id, badge_id, earned_at)
            VALUES (?, ?, ?)
        ''', (user_id, level['badge_id'], datetime.now().isoformat()))
        
        # 更新用户勋章列表
        cursor.execute('SELECT badges FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        badges = json.loads(user['badges'])
        if level['badge_id'] not in badges:
            badges.append(level['badge_id'])
            cursor.execute('''
                UPDATE users SET badges = ? WHERE id = ?
            ''', (json.dumps(badges), user_id))
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'passed': True,
        'message': '恭喜通过本关！',
        'reward_coins': level['reward_coins'],
        'badge_earned': level['badge_id'] is not None,
        'next_level_unlocked': next_level is not None,
        'pass_rate': round(pass_rate * 100, 1)
    }), 200

# ==================== 成长激励系统API ====================

@app.route('/api/badges', methods=['GET'])
def get_badges():
    """获取所有勋章列表"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM badges ORDER BY id')
    badges = cursor.fetchall()
    
    result = []
    for badge in badges:
        result.append({
            'id': badge['id'],
            'name': badge['name'],
            'description': badge['description'],
            'icon_url': badge['icon_url'],
            'rarity': badge['rarity']
        })
    
    conn.close()
    return jsonify(result), 200

@app.route('/api/users/badges', methods=['GET'])
def get_user_badges():
    """获取用户已获得的勋章"""
    user_id = get_current_user(request)
    if not user_id:
        return jsonify({'error': '未授权'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT b.*, ub.earned_at
        FROM badges b
        JOIN user_badges ub ON b.id = ub.badge_id
        WHERE ub.user_id = ?
        ORDER BY ub.earned_at DESC
    ''', (user_id,))
    
    badges = cursor.fetchall()
    
    result = []
    for badge in badges:
        result.append({
            'id': badge['id'],
            'name': badge['name'],
            'description': badge['description'],
            'icon_url': badge['icon_url'],
            'rarity': badge['rarity'],
            'earned_at': badge['earned_at']
        })
    
    conn.close()
    return jsonify(result), 200

@app.route('/api/shop/avatars', methods=['GET'])
def get_shop_avatars():
    """获取头像商店列表"""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM avatars 
        WHERE is_available = 1 
        ORDER BY price, rarity
    ''')
    avatars = cursor.fetchall()
    
    result = []
    for avatar in avatars:
        result.append({
            'id': avatar['id'],
            'name': avatar['name'],
            'image_url': avatar['image_url'],
            'price': avatar['price'],
            'rarity': avatar['rarity']
        })
    
    conn.close()
    return jsonify(result), 200

@app.route('/api/shop/avatars/<int:avatar_id>/purchase', methods=['POST'])
def purchase_avatar(avatar_id):
    """购买头像"""
    user_id = get_current_user(request)
    if not user_id:
        return jsonify({'error': '未授权'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    
    # 获取头像信息
    cursor.execute('SELECT * FROM avatars WHERE id = ?', (avatar_id,))
    avatar = cursor.fetchone()
    
    if not avatar:
        conn.close()
        return jsonify({'error': '头像不存在'}), 404
    
    # 获取用户信息
    cursor.execute('SELECT banana_coins FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    
    if user['banana_coins'] < avatar['price']:
        conn.close()
        return jsonify({'error': '香蕉币不足'}), 400
    
    # 检查是否已购买
    cursor.execute('''
        SELECT id FROM user_purchases 
        WHERE user_id = ? AND item_type = 'avatar' AND item_id = ?
    ''', (user_id, avatar_id))
    
    if cursor.fetchone():
        conn.close()
        return jsonify({'error': '已拥有此头像'}), 400
    
    # 扣除香蕉币
    cursor.execute('''
        UPDATE users 
        SET banana_coins = banana_coins - ?
        WHERE id = ?
    ''', (avatar['price'], user_id))
    
    # 记录购买
    cursor.execute('''
        INSERT INTO user_purchases (user_id, item_type, item_id, price, purchased_at)
        VALUES (?, 'avatar', ?, ?, ?)
    ''', (user_id, avatar_id, avatar['price'], datetime.now().isoformat()))
    
    # 自动设置为当前头像
    cursor.execute('''
        UPDATE users 
        SET avatar = ?
        WHERE id = ?
    ''', (avatar['image_url'], user_id))
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'message': '购买成功',
        'avatar': avatar['image_url'],
        'remaining_coins': user['banana_coins'] - avatar['price']
    }), 200

@app.route('/api/users/purchased-avatars', methods=['GET'])
def get_purchased_avatars():
    """获取用户已购买的头像"""
    user_id = get_current_user(request)
    if not user_id:
        return jsonify({'error': '未授权'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT a.*, up.purchased_at
        FROM avatars a
        JOIN user_purchases up ON a.id = up.item_id
        WHERE up.user_id = ? AND up.item_type = 'avatar'
        ORDER BY up.purchased_at DESC
    ''', (user_id,))
    
    avatars = cursor.fetchall()
    
    result = []
    for avatar in avatars:
        result.append({
            'id': avatar['id'],
            'name': avatar['name'],
            'image_url': avatar['image_url'],
            'rarity': avatar['rarity'],
            'purchased_at': avatar['purchased_at']
        })
    
    conn.close()
    return jsonify(result), 200

# ==================== 统计API ====================

@app.route('/api/users/stats', methods=['GET'])
def get_user_stats():
    """获取用户统计数据"""
    user_id = get_current_user(request)
    if not user_id:
        return jsonify({'error': '未授权'}), 401
    
    conn = get_db()
    cursor = conn.cursor()
    
    # 基本信息
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    
    # 答题统计
    cursor.execute('''
        SELECT COUNT(*) as total, SUM(is_correct) as correct
        FROM user_answers WHERE user_id = ?
    ''', (user_id,))
    answers = cursor.fetchone()
    
    # 关卡进度
    cursor.execute('''
        SELECT COUNT(*) as completed
        FROM user_level_progress 
        WHERE user_id = ? AND status = 'completed'
    ''', (user_id,))
    levels = cursor.fetchone()
    
    # 勋章数量
    cursor.execute('''
        SELECT COUNT(*) as count FROM user_badges WHERE user_id = ?
    ''', (user_id,))
    badges = cursor.fetchone()
    
    conn.close()
    
    return jsonify({
        'user_info': {
            'username': user['username'],
            'nickname': user['nickname'],
            'avatar': user['avatar'],
            'level': user['level'],
            'exp': user['exp']
        },
        'banana_coins': user['banana_coins'],
        'levels_completed': levels['completed'],
        'total_answers': answers['total'],
        'correct_answers': answers['correct'],
        'accuracy_rate': round(answers['correct'] / max(answers['total'], 1) * 100, 1),
        'badges_earned': badges['count'],
        'unlocked_levels': json.loads(user['unlocked_levels'])
    }), 200

# ==================== 健康检查 ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'message': '🍌 香蕉大冒险游戏服务器运行中',
        'version': '2.0.0',
        'features': ['用户管理', '关卡系统', '题目系统', '成长激励', '头像商店']
    }), 200

# ==================== 应用启动 ====================

if __name__ == '__main__':
    # 初始化数据库
    if not os.path.exists(DATABASE):
        init_db()
    else:
        print("✅ 数据库已存在，跳过初始化")
    
    print("\n" + "="*60)
    print("🍌 香蕉大冒险 - 完整游戏化学习系统")
    print("="*60)
    print(f"🌐 地址: http://localhost:5000")
    print(f"💾 数据库: {os.path.abspath(DATABASE)}")
    print(f"🔑 默认账号: admin/admin123")
    print("="*60)
    print("\n📚 API 端点:")
    print("  认证: /api/auth/register, /api/auth/login")
    print("  用户: /api/users/profile, /api/users/stats")
    print("  关卡: /api/levels, /api/levels/<id>")
    print("  答题: /api/levels/<id>/start, /api/questions/<id>/answer")
    print("  激励: /api/badges, /api/shop/avatars")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
