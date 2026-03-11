import json
import os
from ..models.user import User

class UserService:
    def __init__(self, storage_file="users.json"):
        self.storage_file = storage_file
        self.users = self._load_users()
    
    def _load_users(self):
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    users = {}
                    for user_id, user_data in data.items():
                        user = User(
                            username=user_data['username'],
                            email=user_data['email'],
                            password_hash=user_data['password_hash']
                        )
                        user.__dict__.update({
                            'id': user_id,
                            'nickname': user_data.get('nickname', user_data['username']),
                            'avatar': user_data.get('avatar', 'default.png'),
                            'bio': user_data.get('bio', ''),
                            'banana_coins': user_data.get('banana_coins', 100),
                            'unlocked_levels': user_data.get('unlocked_levels', [1]),
                            'achievements': user_data.get('achievements', []),
                            'purchased_avatars': user_data.get('purchased_avatars', []),
                            'total_score': user_data.get('total_score', 0),
                            'current_streak': user_data.get('current_streak', 0),
                            'created_at': user_data.get('created_at'),
                            'media_watch': user_data.get('media_watch', {}),
                            'purchased_avatars': user_data.get('purchased_avatars', [])
                        })
                        users[user_id] = user
                    return users
            except:
                pass
        
        # 创建默认用户
        admin = User("admin", "admin@banana.com", "admin123")
        admin.nickname = "管理员"
        admin.banana_coins = 1000
        admin.unlocked_levels = [1, 2, 3]
        
        demo = User("demo", "demo@banana.com", "demo123")
        demo.nickname = "演示用户"
        
        return {
            admin.id: admin,
            demo.id: demo
        }
    
    def _save_users(self):
        try:
            data = {
                user_id: {
                    'username': user.username,
                    'email': user.email,
                    'password_hash': user.password_hash,
                    'nickname': user.nickname,
                    'avatar': user.avatar,
                    'bio': user.bio,
                    'banana_coins': user.banana_coins,
                    'unlocked_levels': user.unlocked_levels,
                    'achievements': user.achievements,
                    'total_score': user.total_score,
                    'media_watch': getattr(user, 'media_watch', {}),
                    'purchased_avatars': getattr(user, 'purchased_avatars', []),
                    'current_streak': user.current_streak,
                    'created_at': user.created_at
                }
                for user_id, user in self.users.items()
            }
            
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except:
            return False
    
    def create_user(self, username, email, password, **kwargs):
        for user in self.users.values():
            if user.username == username:
                return None, "用户名已存在"
        
        user = User(username, email, password, **kwargs)
        self.users[user.id] = user
        
        if self._save_users():
            return user, None
        return None, "保存失败"
    
    def authenticate_user(self, username, password):
        for user in self.users.values():
            if user.username == username and user.check_password(password):
                return user, None
        return None, "用户名或密码错误"
    
    def get_user_by_id(self, user_id):
        return self.users.get(user_id)
    
    def get_user_by_username(self, username):
        for user in self.users.values():
            if user.username == username:
                return user
        return None

    def update_user(self, user_id, **kwargs):
        user = self.get_user_by_id(user_id)
        if not user:
            return None, '用户不存在'
        allowed = ['nickname', 'avatar', 'bio']
        changed = False
        for k, v in kwargs.items():
            if k in allowed:
                setattr(user, k, v)
                changed = True
        if changed and self._save_users():
            return user, None
        elif changed:
            return None, '保存失败'
        return user, None

    def add_user_coins(self, user_id, amount):
        user = self.get_user_by_id(user_id)
        if not user:
            return None, '用户不存在'
        try:
            user.add_coins(int(amount))
            if self._save_users():
                return user.banana_coins, None
            return None, '保存失败'
        except Exception as e:
            return None, str(e)

    def record_media_progress(self, user_id, question_id, percent=None, watched_seconds=None, total_seconds=None, timestamp=None):
        """记录用户对某个视频/音频题目的播放进度证据，保存在 user.media_watch 下。"""
        user = self.get_user_by_id(user_id)
        if not user:
            return None, '用户不存在'
        try:
            if not hasattr(user, 'media_watch') or user.media_watch is None:
                user.media_watch = {}
            user.media_watch[str(question_id)] = {
                'percent': float(percent) if percent is not None else None,
                'watched_seconds': float(watched_seconds) if watched_seconds is not None else None,
                'total_seconds': float(total_seconds) if total_seconds is not None else None,
                'timestamp': timestamp
            }
            if self._save_users():
                return user.media_watch[str(question_id)], None
            return None, '保存失败'
        except Exception as e:
            return None, str(e)

    def get_media_progress(self, user_id, question_id):
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        return getattr(user, 'media_watch', {}).get(str(question_id))

    def add_unlocked_level(self, user_id, level_id):
        """为用户添加已解锁的关卡（去重），并持久化保存。"""
        user = self.get_user_by_id(user_id)
        if not user:
            return None, '用户不存在'
        try:
            if not hasattr(user, 'unlocked_levels') or user.unlocked_levels is None:
                user.unlocked_levels = []
            if level_id not in user.unlocked_levels:
                user.unlocked_levels.append(level_id)
            if self._save_users():
                return user.unlocked_levels, None
            return None, '保存失败'
        except Exception as e:
            return None, str(e)

    def add_purchased_avatar(self, user_id, avatar_id):
        """记录用户购买的头像 id（去重）并持久化。"""
        user = self.get_user_by_id(user_id)
        if not user:
            return None, '用户不存在'
        try:
            if not hasattr(user, 'purchased_avatars') or user.purchased_avatars is None:
                user.purchased_avatars = []
            if avatar_id not in user.purchased_avatars:
                user.purchased_avatars.append(avatar_id)
            if self._save_users():
                return user.purchased_avatars, None
            return None, '保存失败'
        except Exception as e:
            return None, str(e)

    def get_purchased_avatars(self, user_id):
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        return getattr(user, 'purchased_avatars', [])

user_service = UserService()
