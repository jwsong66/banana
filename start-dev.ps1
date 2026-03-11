# start-dev.ps1 - 开发模式启动脚本（无需等待 Docker）
Write-Host "🍌 Banana Adventure - Development Mode Start" -ForegroundColor Cyan
Write-Host "=" * 50

$ProjectRoot = $PSScriptRoot
Write-Host "Project Path: $ProjectRoot"

# 1. 启动 VS Code
Write-Host "1. Starting VS Code..." -ForegroundColor Yellow
Start-Process "code" -ArgumentList "$ProjectRoot" -NoNewWindow

# 2. 设置后端
Write-Host "2. Setting up backend..." -ForegroundColor Yellow
cd backend

# 检查虚拟环境
if (-not (Test-Path "venv")) {
    Write-Host "   Creating Python virtual environment..." -ForegroundColor Gray
    python -m venv venv
}

# 激活虚拟环境
Write-Host "   Activating virtual environment..." -ForegroundColor Gray
.\venv\Scripts\Activate.ps1

# 安装依赖
Write-Host "   Installing dependencies..." -ForegroundColor Gray
if (Test-Path "requirements.txt") {
    pip install -r requirements.txt
} else {
    # 创建基本依赖
    @"
Flask==2.3.3
flask-cors==4.0.0
flask-restx==1.1.0
"@ | Out-File -FilePath "requirements.txt" -Encoding UTF8
    pip install -r requirements.txt
}

# 创建 run-dev.py
Write-Host "   Creating development server..." -ForegroundColor Gray
@"
from flask import Flask, jsonify
from flask_cors import CORS
import json
import time

app = Flask(__name__)
CORS(app)

# 模拟 Neo4j 数据
def get_neo4j_simulation():
    return {
        "nodes": [
            {"id": "1", "label": "黑猩猩", "type": "species", "family": "人科", "description": "人类的近亲"},
            {"id": "2", "label": "大猩猩", "type": "species", "family": "人科", "description": "最大的灵长类动物"},
            {"id": "3", "label": "猩猩", "type": "species", "family": "人科", "description": "生活在东南亚"},
            {"id": "4", "label": "人类", "type": "species", "family": "人科", "description": "智人"},
            {"id": "5", "label": "狐猴", "type": "species", "family": "狐猴科", "description": "马达加斯加特有"}
        ],
        "edges": [
            {"source": "1", "target": "4", "type": "closest_relative", "label": "最近亲属"},
            {"source": "2", "target": "4", "type": "distant_relative", "label": "远亲"},
            {"source": "3", "target": "1", "type": "same_family", "label": "同科"},
            {"source": "5", "target": "1", "type": "different_family", "label": "不同科"}
        ]
    }

@app.route('/')
def home():
    return jsonify({
        "message": "🍌 Banana Adventure Backend (Development Mode)",
        "status": "running",
        "mode": "simulation",
        "neo4j": "not_required",
        "endpoints": {
            "health": "/api/health",
            "graph": "/api/graph",
            "species": "/api/species",
            "auth": "/api/auth/login"
        }
    })

@app.route('/api/health')
def health():
    return jsonify({
        "status": "healthy",
        "timestamp": time.time(),
        "mode": "development_simulation"
    })

@app.route('/api/graph')
def graph():
    return jsonify(get_neo4j_simulation())

@app.route('/api/species')
def species():
    return jsonify([
        {
            "id": 1,
            "name": "黑猩猩",
            "scientific_name": "Pan troglodytes",
            "habitat": "非洲热带雨林",
            "conservation_status": "濒危",
            "intelligence": "高"
        },
        {
            "id": 2,
            "name": "大猩猩",
            "scientific_name": "Gorilla gorilla",
            "habitat": "非洲山地森林",
            "conservation_status": "濒危",
            "intelligence": "高"
        },
        {
            "id": 3,
            "name": "猩猩",
            "scientific_name": "Pongo pygmaeus",
            "habitat": "婆罗洲和苏门答腊",
            "conservation_status": "极危",
            "intelligence": "高"
        }
    ])

@app.route('/api/auth/login', methods=['POST'])
def login():
    return jsonify({
        "message": "Login successful (simulation)",
        "token": "dev-jwt-token-simulation",
        "user": {
            "id": "dev-user-001",
            "username": "developer",
            "avatar": "monkey.png",
            "banana_coins": 100
        }
    })

if __name__ == '__main__':
    print("=" * 50)
    print("🍌 Banana Adventure - Development Server")
    print("=" * 50)
    print("Mode: Simulation (No Neo4j required)")
    print("URL: http://localhost:5000")
    print("API: http://localhost:5000/api/health")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)
"@ | Out-File -FilePath "run-dev.py" -Encoding UTF8

# 回到根目录
cd ..

# 3. 设置前端
Write-Host "3. Setting up frontend..." -ForegroundColor Yellow
cd frontend

if (-not (Test-Path "package.json")) {
    Write-Host "   Creating frontend project..." -ForegroundColor Gray
    
    # 创建 package.json
    @'
{
  "name": "banana-adventure-frontend",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "vue": "^3.3.4",
    "axios": "^1.5.0",
    "vue-router": "^4.2.4"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^4.2.3",
    "vite": "^4.4.5"
  }
}
'@ | Out-File -FilePath "package.json" -Encoding UTF8
    
    # 创建 vite.config.js
    @'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000,
    host: true,
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true
      }
    }
  }
})
'@ | Out-File -FilePath "vite.config.js" -Encoding UTF8
    
    # 创建 index.html
    New-Item -ItemType Directory -Path "public" -Force 2>$null
    @'
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>🍌 香蕉大冒险</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { 
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      min-height: 100vh;
    }
  </style>
</head>
<body>
  <div id="app"></div>
  <script type="module" src="/src/main.js"></script>
</body>
</html>
'@ | Out-File -FilePath "index.html" -Encoding UTF8
    
    # 创建 src 目录和文件
    New-Item -ItemType Directory -Path "src" -Force 2>$null
    
    @'
import { createApp } from 'vue'
import App from './App.vue'

const app = createApp(App)
app.mount('#app')
'@ | Out-File -FilePath "src/main.js" -Encoding UTF8
    
    @'
<template>
  <div class="app">
    <div class="container">
      <header>
        <h1>🍌 香蕉大冒险</h1>
        <p class="subtitle">灵长类动物知识学习系统</p>
      </header>
      
      <main>
        <div class="status-card">
          <h2>开发模式已启动 🚀</h2>
          <p>后端运行在：<a :href="backendUrl" target="_blank">{{ backendUrl }}</a></p>
          <p>前端运行在：<a :href="frontendUrl" target="_blank">{{ frontendUrl }}</a></p>
          
          <div class="features">
            <div class="feature">
              <h3>🧬 知识图谱模拟</h3>
              <p>无需 Neo4j 数据库即可体验</p>
            </div>
            <div class="feature">
              <h3>🎮 游戏化学习</h3>
              <p>模拟关卡和香蕉币系统</p>
            </div>
            <div class="feature">
              <h3>📊 数据模拟</h3>
              <p>完整的模拟 API 接口</p>
            </div>
          </div>
          
          <div class="actions">
            <button @click="testBackend" class="btn">测试后端 API</button>
            <button @click="openGraph" class="btn btn-primary">查看知识图谱</button>
          </div>
        </div>
      </main>
    </div>
  </div>
</template>

<script>
export default {
  name: 'App',
  data() {
    return {
      backendUrl: 'http://localhost:5000',
      frontendUrl: 'http://localhost:3000'
    }
  },
  methods: {
    async testBackend() {
      try {
        const response = await fetch(this.backendUrl + '/api/health')
        const data = await response.json()
        alert(`后端状态: ${data.status}\n模式: ${data.mode}`)
      } catch (error) {
        alert('后端连接失败，请确保后端正在运行')
      }
    },
    openGraph() {
      window.open(this.backendUrl + '/api/graph', '_blank')
    }
  }
}
</script>

<style scoped>
.app {
  min-height: 100vh;
  color: white;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

header {
  text-align: center;
  margin-bottom: 3rem;
}

header h1 {
  font-size: 3.5rem;
  margin-bottom: 1rem;
}

.subtitle {
  font-size: 1.5rem;
  opacity: 0.9;
}

.status-card {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-radius: 20px;
  padding: 3rem;
  text-align: center;
}

.status-card h2 {
  font-size: 2rem;
  margin-bottom: 2rem;
}

.features {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 2rem;
  margin: 3rem 0;
}

.feature {
  background: rgba(255, 255, 255, 0.05);
  padding: 2rem;
  border-radius: 15px;
  transition: transform 0.3s ease;
}

.feature:hover {
  transform: translateY(-5px);
}

.actions {
  display: flex;
  gap: 1rem;
  justify-content: center;
  margin-top: 2rem;
}

.btn {
  padding: 1rem 2rem;
  border: none;
  border-radius: 50px;
  font-size: 1.1rem;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn:hover {
  transform: scale(1.05);
}

.btn-primary {
  background: #48bb78;
  color: white;
}
</style>
'@ | Out-File -FilePath "src/App.vue" -Encoding UTF8
}

Write-Host "   Installing npm packages..." -ForegroundColor Gray
npm install

# 回到根目录
cd ..

# 4. 显示结果
Write-Host ""
Write-Host "✅ Setup Complete!" -ForegroundColor Green
Write-Host "=" * 50
Write-Host ""
Write-Host "🚀 Start Development:" -ForegroundColor Cyan
Write-Host ""
Write-Host "Open 2 terminals in VS Code:" -ForegroundColor White
Write-Host ""
Write-Host "Terminal 1 (Backend):" -ForegroundColor Yellow
Write-Host "  cd backend" -ForegroundColor Gray
Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "  python run-dev.py" -ForegroundColor Gray
Write-Host ""
Write-Host "Terminal 2 (Frontend):" -ForegroundColor Yellow
Write-Host "  cd frontend" -ForegroundColor Gray
Write-Host "  npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "🌐 Access URLs:" -ForegroundColor Cyan
Write-Host "  Frontend: http://localhost:3000" -ForegroundColor White
Write-Host "  Backend:  http://localhost:5000" -ForegroundColor White
Write-Host ""
Write-Host "💡 Note: Running in simulation mode - no Docker/Neo4j required" -ForegroundColor Magenta
Write-Host ""

# 等待用户输入
Read-Host "Press Enter to continue"