from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({
        "message": "✅ 服务器运行正常！",
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "status": "active"
    })

@app.route('/api/health')
def health():
    return jsonify({"status": "healthy", "timestamp": time.time()})

@app.route('/api/test')
def test():
    return jsonify({"test": "success", "server": "banana-adventure"})

@app.route('/routes')
def routes():
    routes_list = []
    for rule in app.url_map.iter_rules():
        routes_list.append({
            "endpoint": rule.endpoint,
            "rule": rule.rule,
            "methods": list(rule.methods)
        })
    return jsonify({"routes": routes_list})

if __name__ == '__main__':
    print("=" * 50)
    print("🍌 香蕉大冒险服务器")
    print("=" * 50)
    print("✅ 禁用自动重启")
    print("🌐 访问: http://localhost:5000/")
    print("🔧 调试: http://localhost:5000/routes")
    print("=" * 50)
    
    # 关键：禁用自动重启
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,          # 保持调试模式
        use_reloader=False   # 禁用自动重启！
    )