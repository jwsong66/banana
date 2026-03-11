from app import create_app, db
from app.models.user import User
from app.models.question import Question
from datetime import datetime

app = create_app()

with app.app_context():
    print("开始初始化数据库...")
    
    # 创建所有表
    db.create_all()
    print("✓ 数据库表创建完成")
    
    # 创建示例用户（如果不存在）
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', email='admin@banana.com')
        admin.set_password('admin123')
        admin.banana_coins = 1000
        admin.unlocked_levels = {'1': True, '2': True, '3': True, '4': True, '5': True}
        admin.medals = [1, 2, 3, 4, 5]
        db.session.add(admin)
        print("✓ 创建管理员用户: admin / admin123")
    
    if not User.query.filter_by(username='test').first():
        test_user = User(username='test', email='test@banana.com')
        test_user.set_password('test123')
        db.session.add(test_user)
        print("✓ 创建测试用户: test / test123")
    
    # 创建示例题目（如果不存在）
    if Question.query.count() == 0:
        questions = [
            Question(
                level=1,
                question_type='choice',
                content='灵长类动物最显著的特征是什么？',
                options=['A. 有尾巴', 'B. 大脑发达', 'C. 四肢行走', 'D. 夜行性'],
                correct_answer='B',
                explanation='灵长类动物最显著的特征是大脑相对发达，智力较高。',
                knowledge_points=['灵长类特征'],
                difficulty=1,
                reward_coins=10
            ),
            Question(
                level=1,
                question_type='choice',
                content='下列哪种不是灵长类动物？',
                options=['A. 狐猴', 'B. 树懒', 'C. 猩猩', 'D. 猕猴'],
                correct_answer='B',
                explanation='树懒属于披毛目，不是灵长类动物。',
                knowledge_points=['灵长类分类'],
                difficulty=2,
                reward_coins=15
            ),
            Question(
                level=2,
                question_type='choice',
                content='大猩猩主要分布在哪个地区？',
                options=['A. 南美洲', 'B. 非洲', 'C. 亚洲', 'D. 大洋洲'],
                correct_answer='B',
                explanation='大猩猩仅分布于非洲的热带雨林中。',
                knowledge_points=['大猩猩', '栖息地'],
                difficulty=2,
                reward_coins=15
            )
        ]
        
        for q in questions:
            db.session.add(q)
        print("✓ 创建3个示例题目")
    
    db.session.commit()
    print("\n✅ 数据库初始化完成！")
    print("\n示例用户账号：")
    print("  管理员: admin / admin123")
    print("  测试用户: test / test123")
    print("\n数据库文件: banana_adventure.db")
