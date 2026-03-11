from app import create_app, db
from app.models.user import User

app = create_app()

with app.app_context():
    print("🌴 开始初始化数据库...")
    
    # 先尝试创建表
    try:
        db.create_all()
        print("✓ 数据库表创建/已存在")
    except Exception as e:
        print(f"创建表时出错: {e}")
        print("尝试删除旧表...")
        db.drop_all()
        db.create_all()
        print("✓ 重新创建表成功")
    
    # 添加示例用户
    print("添加示例用户...")
    
    # 先删除所有现有用户（避免重复）
    User.query.delete()
    db.session.commit()
    
    # 添加新用户
    users = [
        User(username='admin', email='admin@test.com', password='admin123'),
        User(username='test', email='test@test.com', password='test123'),
        User(username='player', email='player@test.com', password='player123')
    ]
    
    for user in users:
        db.session.add(user)
    
    db.session.commit()
    print(f"✓ 添加了 {len(users)} 个示例用户")
    
    # 验证
    user_count = User.query.count()
    print(f"\n✅ 数据库初始化完成！")
    print(f"📊 用户总数: {user_count}")
    print("👤 用户列表:")
    for user in User.query.all():
        print(f"  - {user.username} ({user.email})")