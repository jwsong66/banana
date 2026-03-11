# ============================================
# 香蕉大冒险开发环境重启脚本
# ============================================

Write-Host "🔄 重启香蕉大冒险开发环境..." -ForegroundColor Yellow

# 先停止
Write-Host "1. 停止现有服务..." -ForegroundColor Cyan
if (Test-Path ".\stop-dev.ps1") {
    .\stop-dev.ps1
} else {
    Write-Host "⚠️  未找到stop-dev.ps1" -ForegroundColor Yellow
}

# 等待
Write-Host "2. 等待清理完成..." -ForegroundColor Cyan
Start-Sleep -Seconds 3

# 再启动
Write-Host "3. 启动服务..." -ForegroundColor Cyan
if (Test-Path ".\start-dev.ps1") {
    .\start-dev.ps1
} else {
    Write-Host "❌ 未找到start-dev.ps1" -ForegroundColor Red
}