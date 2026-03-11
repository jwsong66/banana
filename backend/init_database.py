#!/usr/bin/env python3
"""
初始化Neo4j数据库，创建约束和索引
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.neo4j_service import Neo4jService
from app import create_app

def init_database():
    """初始化数据库"""
    print("🚀 开始初始化数据库...")
    
    app = create_app('development')
    
    with app.app_context():
        neo4j_service = Neo4jService(app)
        
        # 创建约束（确保唯一性）
        constraints = [
            "CREATE CONSTRAINT user_id_unique IF NOT EXISTS FOR (u:User) REQUIRE u.id IS UNIQUE",
            "CREATE CONSTRAINT username_unique IF NOT EXISTS FOR (u:User) REQUIRE u.username IS UNIQUE",
            "CREATE CONSTRAINT email_unique IF NOT EXISTS FOR (u:User) REQUIRE u.email IS UNIQUE",
            "CREATE CONSTRAINT species_id_unique IF NOT EXISTS FOR (s:Species) REQUIRE s.id IS UNIQUE",
            "CREATE CONSTRAINT species_name_unique IF NOT EXISTS FOR (s:Species) REQUIRE s.name IS UNIQUE"
        ]
        
        # 创建索引
        indexes = [
            "CREATE INDEX user_username_index IF NOT EXISTS FOR (u:User) ON (u.username)",
            "CREATE INDEX species_name_index IF NOT EXISTS FOR (s:Species) ON (s.name)",
            "CREATE INDEX species_family_index IF NOT EXISTS FOR (s:Species) ON (s.family)"
        ]
        
        print("📝 创建约束...")
        for constraint in constraints:
            try:
                neo4j_service.execute_query(constraint)
                print(f"  ✅ {constraint}")
            except Exception as e:
                print(f"  ⚠️  跳过: {e}")
        
        print("\n📊 创建索引...")
        for index in indexes:
            try:
                neo4j_service.execute_query(index)
                print(f"  ✅ {index}")
            except Exception as e:
                print(f"  ⚠️  跳过: {e}")
        
        # 创建示例数据
        print("\n🎨 创建示例数据...")
        
        # 创建管理员用户
        admin_query = """
        MERGE (u:User {
            id: 'admin-001',
            username: 'admin',
            email: 'admin@banana.com',
            password_hash: 'pbkdf2:sha256:260000$...',  # 实际密码需要加密
            nickname: '系统管理员',
            avatar: 'admin.png',
            banana_coins: 1000,
            unlocked_levels: [1, 2, 3, 4, 5],
            created_at: datetime().toString()
        })
        RETURN u.username
        """
        
        result = neo4j_service.execute_query(admin_query)
        print(f"  ✅ 创建管理员用户: {result[0]['u.username'] if result else '失败'}")
        
        neo4j_service.close()
    
    print("\n🎉 数据库初始化完成！")
    print("📊 访问 http://localhost:7474 查看数据库")

if __name__ == '__main__':
    init_database()