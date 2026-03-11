from flask import request, jsonify
from flask_restx import Namespace, Resource, fields
from ..services.user_service import user_service
from ..services.jwt_service import token_required

# 创建命名空间
api = Namespace('users', description='用户管理相关操作')

# 定义数据模型
update_profile_model = api.model('UpdateProfile', {
    'nickname': fields.String(description='昵称'),
    'avatar': fields.String(description='头像URL'),
    'bio': fields.String(description='个人简介')
})

@api.route('/profile')
class UserProfile(Resource):
    @token_required
    @api.doc(security='Bearer Auth')
    def get(self):
        """获取当前用户完整信息"""
        user = user_service.get_user_by_id(request.user_id)
        
        if not user:
            return {'message': '用户不存在'}, 404
        
        return {
            'message': '获取用户信息成功',
            'user': user.to_dict()
        }, 200
    
    @token_required
    @api.expect(update_profile_model)
    @api.doc(security='Bearer Auth')
    def put(self):
        """更新用户信息"""
        data = request.json
        
        # 只允许更新特定字段
        allowed_fields = ['nickname', 'avatar', 'bio']
        update_data = {k: v for k, v in data.items() if k in allowed_fields}
        
        if not update_data:
            return {'message': '没有可更新的字段'}, 400
        
        user, error = user_service.update_user(request.user_id, **update_data)
        
        if error:
            return {'message': error}, 400
        
        return {
            'message': '更新用户信息成功',
            'user': user.to_dict()
        }, 200

@api.route('/coins')
class UserCoins(Resource):
    @token_required
    @api.doc(security='Bearer Auth')
    def get(self):
        """获取用户香蕉币数量"""
        user = user_service.get_user_by_id(request.user_id)
        
        if not user:
            return {'message': '用户不存在'}, 404
        
        return {
            'message': '获取香蕉币成功',
            'banana_coins': user.banana_coins
        }, 200
    
    @token_required
    @api.doc(security='Bearer Auth', params={
        'amount': {'description': '添加的香蕉币数量', 'type': 'int', 'required': True}
    })
    def post(self):
        """为用户添加香蕉币（用于测试）"""
        amount = request.args.get('amount', type=int, default=0)
        
        if amount <= 0:
            return {'message': '请输入有效的香蕉币数量'}, 400
        
        new_balance, error = user_service.add_user_coins(request.user_id, amount)
        
        if error:
            return {'message': error}, 400
        
        return {
            'message': f'成功添加 {amount} 香蕉币',
            'banana_coins': new_balance
        }, 200

@api.route('/achievements')
class UserAchievements(Resource):
    @token_required
    @api.doc(security='Bearer Auth')
    def get(self):
        """获取用户成就"""
        user = user_service.get_user_by_id(request.user_id)
        
        if not user:
            return {'message': '用户不存在'}, 404
        
        # 模拟成就数据
        all_achievements = {
            'first_login': {'name': '初次见面', 'description': '第一次登录系统', 'icon': '🎯'},
            'level_master': {'name': '关卡大师', 'description': '完成所有关卡', 'icon': '🏆'},
            'knowledge_explorer': {'name': '知识探索者', 'description': '探索10个物种', 'icon': '🔍'},
            'banana_rich': {'name': '香蕉大亨', 'description': '拥有1000香蕉币', 'icon': '💰'},
            'streak_7': {'name': '持之以恒', 'description': '连续学习7天', 'icon': '🔥'}
        }
        
        user_achievements = []
        for achievement_id in user.achievements:
            if achievement_id in all_achievements:
                achievement = all_achievements[achievement_id]
                achievement['id'] = achievement_id
                user_achievements.append(achievement)
        
        return {
            'message': '获取成就列表成功',
            'achievements': user_achievements,
            'total': len(user_achievements)
        }, 200


@api.route('/purchased-avatars')
class PurchasedAvatars(Resource):
    @token_required
    def get(self):
        """返回用户已购买的头像（当前为简化实现，返回空列表或示例）。"""
        user = user_service.get_user_by_id(request.user_id)
        if not user:
            return {'message': '用户不存在'}, 404

        purchased_ids = user_service.get_purchased_avatars(request.user_id) or []
        # 将 id 列表映射为示例头像数据（生产中应查询数据库）
        avatars_map = {
            1: {'id': 1, 'name': '小猴子', 'image_url': 'monkey1.png', 'price': 50, 'rarity': 'common'},
            2: {'id': 2, 'name': '探险家帽', 'image_url': 'hat_explorer.png', 'price': 120, 'rarity': 'rare'},
            3: {'id': 3, 'name': '学者眼镜', 'image_url': 'glasses.png', 'price': 80, 'rarity': 'uncommon'}
        }
        avatars = [avatars_map.get(int(i)) for i in purchased_ids if avatars_map.get(int(i))]
        return {
            'message': '获取已购头像成功',
            'avatars': avatars
        }, 200

@api.route('/stats')
class UserStats(Resource):
    @token_required
    @api.doc(security='Bearer Auth')
    def get(self):
        """获取用户统计信息"""
        user = user_service.get_user_by_id(request.user_id)
        
        if not user:
            return {'message': '用户不存在'}, 404
        
        return {
            'message': '获取统计信息成功',
            'stats': {
                'total_score': user.total_score,
                'banana_coins': user.banana_coins,
                'unlocked_levels': len(user.unlocked_levels),
                'achievements_count': len(user.achievements),
                'current_streak': user.current_streak,
                'account_age_days': 1  # 简化版，实际应该计算
            }
        }, 200