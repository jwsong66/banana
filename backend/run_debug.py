#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试模式运行脚本 - 输出详细日志
"""
import os
import sys
import logging

# 设置日志
logging.basicConfig(level=logging.DEBUG)

print("[DEBUG] 开始导入app_db...")
from app_db import app

print("[DEBUG] app_db导入成功")
print("[DEBUG] app对象:", app)
print("[DEBUG] app.config:", app.config)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    
    print("=" * 70)
    print("Banana Adventure - SQLite Backend Server (Debug Mode)")
    print("=" * 70)
    print(f"URL: http://localhost:{port}")
    print(f"Health Check: http://localhost:{port}/api/health")
    print(f"Database: {app.config['DATABASE']}")
    print("=" * 70)
    print("Default Test Accounts:")
    print("  Admin: admin / admin123")
    print("  Demo: demo / demo123")
    print("=" * 70)
    
    print(f"[DEBUG] 启动app.run(host='0.0.0.0', port={port}, debug=False, use_reloader=False)")
    sys.stdout.flush()
    
    try:
        app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False, threaded=True)
    except Exception as e:
        print(f"[ERROR] app.run() 抛出异常: {e}")
        import traceback
        traceback.print_exc()
