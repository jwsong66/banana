from flask import request, jsonify
from flask_restx import Namespace, Resource, fields
from ..services.user_service import user_service
from ..services.jwt_service import jwt_service, token_required

# 创建命名空间
api = Namespace('auth', description='用户认证相关操作')

# 定义数据模型
register_model = api.model('Register', {
    'username': fields.String(required=True, description='用户名', example='banana_explorer'),
    'email': fields.String(required=True, description='邮箱', example='user@example.com'),
    'password': fields.String(required=True, description='密码', example='password123'),
    'nickname': fields.String(description='昵称', example='香蕉探险家')
})

login_model = api.model('Login', {
    'username': fields.String(required=True, description='用户名', example='admin'),
    'password': fields.String(required=True, description='密码', example='admin123')
})

refresh_model = api.model('Refresh', {
    'token': fields.String(required=True, description='刷新令牌')
})

@api.route('/register')
class Register(Resource):
    @api.expect(register_model)
    @api.doc(responses={
        201: '注册成功',
        400: '注册失败'
    })
    def post(self):
        """用户注册"""
        data = request.json
        
        # 验证必填字段
        required_fields = ['username', 'email', 'password']
        for field in required_fields:
            if field not in data:
                return {'message': f'缺少必填字段: {field}'}, 400
        
        # 创建用户
        user, error = user_service.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            nickname=data.get('nickname', data['username'])
        )
        
        if error:
            return {'message': error}, 400
        
        # 生成JWT令牌
        token = jwt_service.create_token(user.id, user.username)
        
        return {
            'message': '注册成功',
            'user': user.to_dict(),
            'token': token
        }, 201

@api.route('/login')
class Login(Resource):
    @api.expect(login_model)
    @api.doc(responses={
        200: '登录成功',
        401: '认证失败'
    })
    def post(self):
        """用户登录"""
        data = request.json
        
        # 验证必填字段
        if 'username' not in data or 'password' not in data:
            return {'message': '请输入用户名和密码'}, 400
        
        # 用户认证
        user, error = user_service.authenticate_user(data['username'], data['password'])
        
        if error:
            return {'message': error}, 401
        
        # 更新连续登录天数（简化版）
        user.current_streak += 1
        
        # 生成JWT令牌
        token = jwt_service.create_token(user.id, user.username)
        
        return {
            'message': '登录成功',
            'user': user.to_dict(),
            'token': token
        }, 200

@api.route('/refresh')
class RefreshToken(Resource):
    @api.expect(refresh_model)
    @api.doc(responses={
        200: '令牌刷新成功',
        401: '令牌无效'
    })
    def post(self):
        """刷新访问令牌"""
        data = request.json
        
        if 'token' not in data:
            return {'message': '缺少令牌'}, 400
        
        # 刷新令牌
        new_token, error = jwt_service.refresh_token(data['token'])
        
        if error:
            return {'message': error}, 401
        
        return {
            'message': '令牌刷新成功',
            'token': new_token
        }, 200

@api.route('/profile')
class Profile(Resource):
    @token_required
    @api.doc(security='Bearer Auth')
    def get(self):
        """获取当前用户信息"""
        user = user_service.get_user_by_id(request.user_id)
        
        if not user:
            return {'message': '用户不存在'}, 404
        
        return {
            'message': '获取用户信息成功',
            'user': user.to_dict()
        }, 200

@api.route('/logout')
class Logout(Resource):
    @token_required
    @api.doc(security='Bearer Auth', responses={
        200: '退出登录成功'
    })
    def post(self):
        """用户退出登录"""
        # 在实际应用中，这里可以将令牌加入黑名单
        # 但JWT是无状态的，通常由客户端删除令牌
        
        return {
            'message': '退出登录成功'
        }, 200