#!/usr/bin/env python3
"""
香蕉大冒险后端启动文件 - 完整版
"""
import os
import sys
from flask import Flask, jsonify, request, redirect
from flask_cors import CORS
from flask_restx import Api

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入API
from app.api.auth import api as auth_api
from app.api.user import api as user_api
from app.api.knowledge import api as knowledge_api
from app.api.game import api as game_api

def create_app():
    """创建Flask应用"""
    app = Flask(__name__)
    CORS(app)
    
    # 配置
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    app.config['JSON_AS_ASCII'] = False  # 支持中文
    
    # 创建RESTX API
    api = Api(
        app,
        version='1.0',
        title='香蕉大冒险 API',
        description='香蕉大冒险 - 灵长类动物知识学习系统 API',
        doc='/api/docs',
        authorizations={
            'Bearer Auth': {
                'type': 'apiKey',
                'in': 'header',
                'name': 'Authorization',
                'description': '输入: Bearer <your_token>'
            }
        }
    )
    
    # 注册API命名空间
    api.add_namespace(auth_api, path='/api/auth')
    api.add_namespace(user_api, path='/api/users')
    api.add_namespace(knowledge_api, path='/api/knowledge')
    api.add_namespace(game_api, path='/api/game')
    
    # 添加基础路由
    @app.route('/')
    def home():
        return jsonify({
            "message": "🍌 香蕉大冒险后端 API",
            "status": "running",
            "version": "1.0.0",
            "documentation": "/api/docs",
            "endpoints": {
                "auth": "/api/auth",
                "users": "/api/users",
                "knowledge": "/api/graph",
                "game": "/api/game"
            }
        })
    
    @app.route('/api/health')
    def health():
        return jsonify({
            "status": "healthy",
            "service": "banana-adventure-api",
            "timestamp": "2024-01-01T00:00:00Z"  # 实际应该用datetime
        })

    # 顶级题目提交路由（兼容旧前端调用 /api/questions/<id>/answer）
    # 该路由会在已加载的 game 模块中查找题目并进行简单判分
    try:
        from app.api import game as game_module

        @app.route('/api/questions/<string:question_id>/answer', methods=['POST'])
        def submit_question_answer(question_id):
            payload = request.get_json() or {}
            answer = payload.get('answer')
            # 在所有关卡中查找题目
            for lvl in getattr(game_module, 'LEVELS', {}).values():
                for q in lvl.get('questions', []):
                    if str(q.get('id')) == str(question_id):
                        correct = str(answer) == str(q.get('correct_answer'))
                        points = q.get('points', 0) if correct else 0
                        return jsonify({
                            'is_correct': correct,
                            'points_earned': points,
                            'explanation': q.get('explanation', ''),
                            'correct_answer': None if correct else q.get('correct_answer')
                        })
            return jsonify({'error': '题目未找到'}), 404
        # 兼容旧前端对顶级 shop 路由的调用，重定向到 /api/game 下的实现
        @app.route('/api/shop/avatars', methods=['GET'])
        def shop_avatars_compat():
            return redirect('/api/game/shop/avatars', code=302)

        @app.route('/api/shop/avatars/<int:avatar_id>/purchase', methods=['POST'])
        def shop_purchase_compat(avatar_id):
            # 使用 307 保留请求方法和 body，转发到新的命名空间实现
            return redirect(f'/api/game/shop/avatars/{avatar_id}/purchase', code=307)
    except Exception:
        pass
    
    return app

if __name__ == '__main__':
    # 创建应用
    app = create_app()
    
    # 获取端口
    port = int(os.environ.get('PORT', 5000))
    
    print("=" * 50)
    print("🍌 香蕉大冒险后端服务器")
    print("=" * 50)
    print(f"🌐 地址: http://localhost:{port}")
    print(f"📚 API文档: http://localhost:{port}/api/docs")
    print(f"🔑 默认账号: admin / admin123")
    print(f"🔑 演示账号: demo / demo123")
    print("=" * 50)
    
    # 启动服务器
    app.run(host='0.0.0.0', port=port, debug=True)