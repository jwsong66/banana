#!/usr/bin/env python
# 一次性修复所有问题
import sys
import os

print("🔧 开始修复数据库问题...")

# 1. 检查文件
print("\n1. 检查关键文件...")
files = [
    ('app/models/user.py', 'models/user.py'),
    ('app/api/auth.py', 'api/auth.py'),
    ('init_simple_db.py', 'init_simple_db.py')
]

for file_path, display_name in files:
    if os.path.exists(file_path):
        print(f"   ✓ {display_name}")
        
        # 检查内容
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            if 'password_hash' in content and 'password' in content:
                print(f"     ⚠️  同时包含 password 和 password_hash")
            elif 'password_hash' in content:
                print(f"     ⚠️  使用 password_hash")
            elif 'password' in content:
                print(f"     ✓  使用 password")
    else:
        print(f"   ✗ {display_name} 不存在")

# 2. 修复数据库
print("\n2. 修复数据库...")
try:
    from app import create_app, db
    from app.models.user import User
    
    app = create_app()
    
    with app.app_context():
        # 删除旧表
        try:
            db.drop_all()
            print("   ✓ 删除旧表")
        except:
            print("   ℹ️ 没有旧表可删除")
        
        # 创建新表
        db.create_all()
        print("   ✓ 创建新表")
        
        # 添加用户
        User.query.delete()  # 清空表
        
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
    print(f"   ✗ 修复失败: {e}")
    sys.exit(1)

print("\n✅ 修复完成！")
print("\n下一步:")
print("1. 运行: python run.py")
print("2. 在另一个终端测试: curl http://127.0.0.1:5000/api/auth/users")