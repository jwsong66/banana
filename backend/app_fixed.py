from flask import Flask, jsonify, request
import time

app = Flask(__name__)

# ============ 路由从这里开始 ============

@app.route('/')
def home():
    return jsonify({
        "message": "✅ 香蕉大冒险后端正在运行！",
        "status": "success",
        "endpoints": [
            "/",
            "/home",
            "/api/health",
            "/api/graph",
            "/api/species",
            "/api/test"
        ]
    })

@app.route('/home')
def html_home():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>🍌 香蕉大冒险</title>
        <style>
            body { 
                font-family: Arial, sans-serif; 
                padding: 40px; 
                text-align: center; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                min-height: 100vh;
            }
            .container { max-width: 800px; margin: 0 auto; }
            h1 { font-size: 2.5rem; margin: 20px 0; }
            .status { 
                background: rgba(255,255,255,0.1); 
                padding: 20px; 
                border-radius: 10px;
                margin: 20px 0;
            }
            .endpoint {
                background: rgba(255,255,255,0.05);
                padding: 15px;
                margin: 10px;
                border-radius: 8px;
                text-align: left;
            }
            code { 
                background: rgba(0,0,0,0.3); 
                padding: 2px 6px; 
                border-radius: 4px;
                font-family: monospace;
            }
            button {
                padding: 10px 20px;
                background: #48bb78;
                color: white;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                margin: 5px;
                font-weight: bold;
            }
            button:hover { background: #38a169; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🍌 香蕉大冒险 API 服务器</h1>
            <p>服务器正在运行！</p>
            
            <div class="status">
                <h3>✅ 状态：运行正常</h3>
                <p>时间：''' + time.strftime("%Y-%m-%d %H:%M:%S") + '''</p>
            </div>
            
            <div class="endpoint">
                <strong>API 端点：</strong>
                <ul>
                    <li><code>/</code> - JSON 主页</li>
                    <li><code>/api/health</code> - 健康检查</li>
                    <li><code>/api/graph</code> - 知识图谱数据</li>
                    <li><code>/api/species</code> - 物种列表</li>
                    <li><code>/api/test</code> - 测试工具</li>
                </ul>
            </div>
            
            <div style="margin-top: 30px;">
                <button onclick="testApi('/api/health')">测试健康检查</button>
                <button onclick="testApi('/api/graph')">测试知识图谱</button>
                <button onclick="testApi('/api/species')">测试物种列表</button>
            </div>
            
            <div id="result" style="margin-top: 20px; padding: 15px; background: rgba(0,0,0,0.3); border-radius: 5px; display: none;">
                <pre style="white-space: pre-wrap; text-align: left;"></pre>
            </div>
        </div>
        
        <script>
            async function testApi(url) {
                const resultDiv = document.getElementById('result');
                const pre = resultDiv.querySelector('pre');
                
                try {
                    pre.textContent = '正在请求 ' + url + '...';
                    resultDiv.style.display = 'block';
                    
                    const response = await fetch(url);
                    const data = await response.json();
                    
                    pre.textContent = '✅ 请求成功：\\n' + JSON.stringify(data, null, 2);
                } catch (error) {
                    pre.textContent = '❌ 请求失败：' + error.message;
                }
            }
            
            // 自动测试健康检查
            window.onload = function() {
                setTimeout(() => testApi('/api/health'), 1000);
            }
        </script>
    </body>
    </html>
    '''

@app.route('/api/health')
def health():
    return jsonify({
        "status": "healthy",
        "service": "banana-adventure",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "version": "1.0.0"
    })

@app.route('/api/graph')
def graph():
    return jsonify({
        "nodes": [
            {"id": "1", "label": "Chimpanzee", "type": "species"},
            {"id": "2", "label": "Gorilla", "type": "species"},
            {"id": "3", "label": "Orangutan", "type": "species"}
        ],
        "edges": [
            {"source": "1", "target": "2", "relation": "same_family"},
            {"source": "2", "target": "3", "relation": "same_family"}
        ]
    })

@app.route('/api/species')
def species():
    return jsonify([
        {"id": 1, "name": "Chimpanzee", "scientific_name": "Pan troglodytes"},
        {"id": 2, "name": "Gorilla", "scientific_name": "Gorilla gorilla"},
        {"id": 3, "name": "Orangutan", "scientific_name": "Pongo pygmaeus"}
    ])

@app.route('/api/test')
def test():
    return jsonify({
        "message": "测试路由",
        "available_tests": [
            {"url": "/api/health", "method": "GET"},
            {"url": "/api/graph", "method": "GET"},
            {"url": "/api/species", "method": "GET"}
        ],
        "test_accounts": {
            "admin": "admin / admin123",
            "demo": "demo / demo123"
        }
    })

# ============ 启动服务器 ============
if __name__ == '__main__':
    print("=" * 60)
    print("🍌 香蕉大冒险 - 简化版服务器")
    print("=" * 60)
    print("正在启动服务器...")
    print()
    print("🌐 访问地址：")
    print("  1. JSON 主页：http://localhost:5000/")
    print("  2. HTML 界面：http://localhost:5000/home")
    print("  3. 健康检查：http://localhost:5000/api/health")
    print("  4. 知识图谱：http://localhost:5000/api/graph")
    print("  5. 物种列表：http://localhost:5000/api/species")
    print()
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)