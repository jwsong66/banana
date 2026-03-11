import os
import sys

def create_structure():
    """创建项目目录结构"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 目录结构
    dirs = [
        'app/api',
        'app/models', 
        'app/services',
        'app/utils',
        'config',
        'migrations'
    ]
    
    print("创建目录结构...")
    for dir_path in dirs:
        full_path = os.path.join(base_dir, dir_path)
        os.makedirs(full_path, exist_ok=True)
        print(f"  ✓ {dir_path}")
    
    # 创建 __init__.py 文件
    init_files = [
        'app/__init__.py',
        'app/api/__init__.py',
        'app/models/__init__.py',
        'app/services/__init__.py',
        'app/utils/__init__.py',
        'config/__init__.py'
    ]
    
    print("\n创建 __init__.py 文件...")
    for file_path in init_files:
        full_path = os.path.join(base_dir, file_path)
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write('# Auto-generated\n')
        print(f"  ✓ {file_path}")
    
    print("\n✅ 项目结构创建完成！")
    print("\n接下来请运行：")
    print("1. pip install -r requirements.txt")
    print("2. python init_db.py")
    print("3. python run.py")

if __name__ == '__main__':
    create_structure() 
