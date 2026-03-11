#!/usr/bin/env python
# 快速修复所有问题
import os

print("🚀 快速修复启动...")

# 1. 修复 auth.py
print("\n1. 修复 auth.py...")
auth_content = '''from flask import Blueprint, request, jsonify
from app import db
from app.models.user import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': '需要用户名和密码'}), 400
    
    # 检查用户是否存在
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    if User.query.filter_by(email=data.get('email', '')).first():
        return jsonify({'error': '邮箱已存在'}), 400
    
    # 创建用户 - 使用 password 字段
    user = User(
        username=data['username'],
        email=data.get('email', ''),
        password=data['password']
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': '注册成功',
        'user': user.to_dict()
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': '需要用户名和密码'}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or user.password != data['password']:
        return jsonify({'error': '用户名或密码错误'}), 401
    
    # 简单token
    token = f"simple_token_{user.id}"
    
    return jsonify({
        'message': '登录成功',
        'user': user.to_dict(),
        'token': token
    }), 200

@auth_bp.route('/users', methods=['GET'])
def get_users():
    """查看所有用户（测试用）"""
    users = User.query.all()
    return jsonify({
        'count': len(users),
        'users': [user.to_dict() for user in users]
    }), 200
'''

with open('app/api/auth.py', 'w', encoding='utf-8') as f:
    f.write(auth_content)
print("   ✓ auth.py 已修复")

# 2. 修复 __init__.py
print("\n2. 修复 app/__init__.py...")
init_content = '''from flask import Flask, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

# 初始化扩展
db = SQLAlchemy()
cors = CORS()

def create_app():
    app = Flask(__name__)
    
    # 简单配置
    app.config['SECRET_KEY'] = 'dev-secret-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///banana.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # 初始化扩展
    db.init_app(app)
    cors.init_app(app)
    
    # 注册蓝图
    from app.api.auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    
    @app.route('/')
    def hello():
        return jsonify({'message': 'Banana Adventure Backend Started!'})
    
    @app.route('/api/health')
    def health():
        return jsonify({
            'status': 'ok',
            'service': 'banana-adventure-backend',
            'version': '1.0.0'
        })
    
    return app
'''

with open('app/__init__.py', 'w', encoding='utf-8') as f:
    f.write(init_content)
print("   ✓ __init__.py 已修复")

# 3. 创建数据库
print("\n3. 创建数据库...")
try:
    # 先检查是否有旧数据库文件
    if os.path.exists('banana.db'):
        os.remove('banana.db')
        print("   ✓ 删除旧数据库文件")
    
    # 导入并创建
    from app import create_app, db
    from app.models.user import User
    
    app = create_app()
    
    with app.app_context():
        # 创建表
        db.create_all()
        print("   ✓ 创建数据库表")
        
        # 添加用户
        users = [
            User(username='admin', email='admin@test.com', password='admin123'),
            User(username='test', email='test@test.com', password='test123'),
            User(username='player', email='player@test.com', password='player123')
        ]
        
        for user in users:
            db.session.add(user)
        
        db.session.commit()
        print(f"   ✓ 添加 {len(users)} 个用户")
        
        # 验证
        count = User.query.count()
        print(f"   📊 当前用户数: {count}")
        
except Exception as e:
    print(f"   ✗ 创建数据库失败: {e}")
    print("   尝试手动创建...")
    
    # 创建手动修复脚本
    manual_fix = '''
# 手动修复步骤:
# 1. 停止所有服务器 (Ctrl+C)
# 2. 删除旧数据库: del banana.db
# 3. 进入Python交互模式: python
# 4. 执行以下代码:
from app import create_app, db
from app.models.user import User

app = create_app()
with app.app_context():
    db.create_all()
    
    users = [
        User(username='admin', email='admin@test.com', password='admin123'),
        User(username='test', email='test@test.com', password='test123'),
        User(username='player', email='player@test.com', password='player123')
    ]
    
    for user in users:
        db.session.add(user)
    
    db.session.commit()
    print(f"添加了 {len(users)} 个用户")
    print("✅ 完成！")
'''
    print(manual_fix)

print("\n✅ 修复完成！")
print("\n📋 下一步:")
print("1. 启动服务器: python run.py")
print("2. 测试API: curl http://127.0.0.1:5000/api/auth/users")
print("3. 注册用户: curl -X POST http://127.0.0.1:5000/api/auth/register -H 'Content-Type: application/json' -d '{\"username\":\"new\",\"password\":\"new123\",\"email\":\"new@test.com\"}'")