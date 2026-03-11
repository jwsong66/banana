from app import create_app, db
from app.models.user import User

app = create_app()

with app.app_context():
    print("🛠️ 修复数据库...")
    
    try:
        # 尝试创建表
        db.create_all()
        print("✓ 表创建成功")
    except Exception as e:
        print(f"✗ 表创建失败: {e}")
        print("尝试删除并重新创建...")
        
        db.drop_all()
        db.create_all()
        print("✓ 重新创建表成功")
    
    # 检查用户表
    user_count = User.query.count()
    print(f"📊 当前用户数: {user_count}")
    
    if user_count == 0:
        print("添加示例用户...")
        users = [
            User(username='admin', email='admin@test.com', password='admin123'),
            User(username='test', email='test@test.com', password='test123'),
            User(username='player', email='player@test.com', password='player123')
        ]
        
        for user in users:
            db.session.add(user)
        
        db.session.commit()
        print(f"✓ 添加了 {len(users)} 个用户")
    
    print("\n✅ 数据库修复完成！")
    print(f"用户总数: {User.query.count()}")