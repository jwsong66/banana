import jwt
import datetime
from functools import wraps
from flask import request, jsonify

class JWTService:
    def __init__(self, secret_key="banana-secret-key", algorithm="HS256"):
        self.secret_key = secret_key
        self.algorithm = algorithm
    
    def create_token(self, user_id, username, expires_in=3600):
        payload = {
            'user_id': user_id,
            'username': username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=expires_in),
            'iat': datetime.datetime.utcnow()
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def verify_token(self, token):
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload, None
        except jwt.ExpiredSignatureError:
            return None, "令牌已过期"
        except jwt.InvalidTokenError:
            return None, "无效令牌"

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
        
        if not token:
            return jsonify({'message': '缺少令牌'}), 401
        
        jwt_service = JWTService()
        payload, error = jwt_service.verify_token(token)
        
        if error:
            return jsonify({'message': error}), 401
        
        request.user_id = payload['user_id']
        request.username = payload['username']
        
        return f(*args, **kwargs)
    return decorated

jwt_service = JWTService()
