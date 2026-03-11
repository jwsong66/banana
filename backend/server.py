#!/usr/bin/env python
"""
绝对能运行的服务器 - 一个文件解决所有问题
"""
from flask import Flask, jsonify
import time

# 创建应用
app = Flask(__name__)

# 主页
@app.route('/')
def home():
    return jsonify({
        "message": "✅ 服务器正在运行！",
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "endpoints": ["/", "/api/health", "/api/test"]
    })

# 健康检查
@app.route('/api/health')
def health():
    return jsonify({"status": "healthy"})

# 测试路由
@app.route('/api/test')
def test():
    return jsonify({"message": "测试成功"})

# 显示所有路由
@app.route('/routes')
def show_routes():
    routes = []
    for rule in app.url_map.iter_rules():
        routes.append({
            "endpoint": rule.endpoint,
            "methods": list(rule.methods),
            "rule": rule.rule
        })
    return jsonify({"routes": routes})

if __name__ == '__main__':
    print("=" * 50)
    print("启动服务器...")
    print("访问: http://localhost:5000/")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)