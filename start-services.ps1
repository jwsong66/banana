# 启动后端和前端服务脚本

Write-Host "启动服务..." -ForegroundColor Cyan

# 停止现有的进程
Write-Host "停止现有进程..." -ForegroundColor Yellow
Get-Process python,node -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# 启动后端
Write-Host "启动后端服务..." -ForegroundColor Green
Push-Location "C:\Users\86186\Desktop\banana-adventure-new\backend"
python app_db.py &
Start-Sleep -Seconds 3
Pop-Location

# 启动前端
Write-Host "启动前端服务..." -ForegroundColor Green
Push-Location "C:\Users\86186\Desktop\banana-adventure-new\frontend"
npm run dev &
Start-Sleep -Seconds 3
Pop-Location

Write-Host "所有服务已启动！" -ForegroundColor Cyan
Write-Host "前端: http://localhost:3000" -ForegroundColor Yellow
Write-Host "后端: http://localhost:5000" -ForegroundColor Yellow
Write-Host "使用 admin/admin123 登录" -ForegroundColor Yellow

