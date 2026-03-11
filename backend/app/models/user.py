import uuid
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User:
    def __init__(self, username, email, password=None, **kwargs):
        self.id = str(uuid.uuid4())
        self.username = username
        self.email = email
        self.created_at = datetime.utcnow().isoformat()
        
        self.nickname = kwargs.get('nickname', username)
        self.avatar = kwargs.get('avatar', 'default.png')
        self.bio = kwargs.get('bio', '')
        
        self.banana_coins = kwargs.get('banana_coins', 100)
        self.unlocked_levels = kwargs.get('unlocked_levels', [1])
        self.achievements = kwargs.get('achievements', [])
        # 已购买头像 id 列表
        self.purchased_avatars = kwargs.get('purchased_avatars', [])
        self.total_score = kwargs.get('total_score', 0)
        self.current_streak = kwargs.get('current_streak', 0)
        # 存储媒体播放进度与证据，key 为 question_id
        self.media_watch = kwargs.get('media_watch', {})
        
        if password:
            self.set_password(password)
        else:
            self.password_hash = kwargs.get('password_hash')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'nickname': self.nickname,
            'avatar': self.avatar,
            'bio': self.bio,
            'banana_coins': self.banana_coins,
            'unlocked_levels': self.unlocked_levels,
            'achievements': self.achievements,
            'total_score': self.total_score,
            'current_streak': self.current_streak,
            'media_watch': self.media_watch,
            'purchased_avatars': self.purchased_avatars,
            'created_at': self.created_at
        }
    
    def add_coins(self, amount):
        self.banana_coins += amount
        return self.banana_coins
