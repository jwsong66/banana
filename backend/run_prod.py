#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
生产模式运行脚本 - 禁用调试模式和自动重载
"""
import os
import sys

# 导入app_db应用
from app_db import app

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    
    print("=" * 70)
    print("Banana Adventure - SQLite Backend Server (Production Mode)")
    print("=" * 70)
    print(f"URL: http://localhost:{port}")
    print(f"Health Check: http://localhost:{port}/api/health")
    print(f"Database: {app.config['DATABASE']}")
    print("=" * 70)
    print("Default Test Accounts:")
    print("  Admin: admin / admin123")
    print("  Demo: demo / demo123")
    print("=" * 70)
    
    # 禁用调试模式和自动重载，防止Flask冻结
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)
