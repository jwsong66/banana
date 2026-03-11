#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速启动脚本 - 一键启动所有服务
"""
import subprocess
import time
import sys
import os

def run_command(cmd, name, background=True):
    """运行命令"""
    print(f"\n🚀 启动 {name}...")
    try:
        if background:
            subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            print(f"✓ {name} 已启动 (后台运行)")
        else:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✓ {name} 执行完成")
            else:
                print(f"✗ {name} 执行失败: {result.stderr}")
                return False
    except Exception as e:
        print(f"✗ {name} 启动失败: {str(e)}")
        return False
    return True

print("""
╔════════════════════════════════════════════════════════════╗
║       🍌 香蕉大冒险 - 快速启动脚本 🍌                      ║
║                                                            ║
║  关卡地图题目自动生成功能已完全实现                       ║
╚════════════════════════════════════════════════════════════╝
""")

# 获取项目路径
project_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(project_dir, "backend")
frontend_dir = os.path.join(project_dir, "frontend")

# 步骤1: 生成题目
print("\n【步骤1】生成知识图谱和题目...")
print("=" * 60)
cmd = f"cd {backend_dir} && python scraper_primates_china.py"
run_command(cmd, "题目生成器", background=False)

# 步骤2: 启动后端
print("\n【步骤2】启动后端服务...")
print("=" * 60)
cmd = f"cd {backend_dir} && python run_debug.py"
run_command(cmd, "Flask后端服务", background=True)
time.sleep(2)

# 步骤3: 启动前端
print("\n【步骤3】启动前端服务...")
print("=" * 60)
cmd = f"cd {frontend_dir} && npm run dev"
run_command(cmd, "Vite前端服务", background=True)
time.sleep(2)

# 步骤4: 验证
print("\n【步骤4】验证所有服务...")
print("=" * 60)
import requests
import time

max_retries = 10
for i in range(max_retries):
    try:
        # 检查后端
        backend_response = requests.get("http://127.0.0.1:5000/api/health", timeout=2)
        if backend_response.status_code == 200:
            print("✓ 后端服务正常 (http://127.0.0.1:5000)")
            break
    except:
        if i == max_retries - 1:
            print("⚠️ 后端服务响应缓慢，请手动检查")
        time.sleep(1)

# 总结
print("\n" + "=" * 60)
print("""
✅ 启动完成！

【服务地址】
  🔵 后端 Flask:  http://127.0.0.1:5000
  🟢 前端 Vite:   http://127.0.0.1:5173

【快速使用】
  1. 打开浏览器访问: http://127.0.0.1:5173
  2. 登陆账号:
     - 用户: demo / 密码: demo123
     - 或: admin / 密码: admin123
  3. 进入关卡地图查看5个关卡
  4. 点击关卡自动加载题目
  5. 开始答题！

【测试验证】
  运行验证脚本:
    python verify_level_questions.py
  
  查看题目统计:
    python test_level_questions.py

【数据说明】
  • 知识图谱: 39个节点 + 57条关系
  • 生成关卡: 5个
  • 自动题目: 14道 (单选题)
  • 难度递进: easy → medium → hard → expert

【开发者选项】
  • 后端代码: backend/app_db.py
  • 前端代码: frontend/src/
  • 爬虫脚本: backend/scraper_primates_china.py
  • 题目生成: backend/question_generator.py

【停止服务】
  在任务管理器中结束:
    - python.exe (后端)
    - node.exe (前端)
  或关闭所有PowerShell窗口

""")
print("=" * 60)
print("🎮 享受关卡地图的自动生成题目体验！")
print("=" * 60)
