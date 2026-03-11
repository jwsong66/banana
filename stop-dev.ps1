# ============================================
# 香蕉大冒险开发环境停止脚本
# 文件名: stop-dev.ps1
# 位置: 项目根目录
# 用法: .\stop-dev.ps1
# ============================================

$Host.UI.RawUI.ForegroundColor = "Yellow"
Write-Host @"

╔═══════════════════════════════════════════╗
║    🍌 香蕉大冒险 - 停止开发环境 🛑        ║
╚═══════════════════════════════════════════╝
"@
$Host.UI.RawUI.ForegroundColor = "White"

# 配置
$ProjectRoot = $PSScriptRoot
$DockerComposeFile = Join-Path $ProjectRoot "docker-compose.yml"
$DockerComposeDevFile = Join-Path $ProjectRoot "docker-compose.dev.yml"

# 选择docker-compose文件
$composeFile = $DockerComposeDevFile
if (-not (Test-Path $composeFile)) {
    $composeFile = $DockerComposeFile
}

Write-Host "🛑 正在停止所有服务..." -ForegroundColor Yellow

# 1. 停止Docker容器
if (Test-Path $composeFile) {
    Write-Host "🐳 停止Docker容器..." -ForegroundColor Cyan
    docker-compose -f $composeFile down
    Write-Host "✅ Docker容器已停止" -ForegroundColor Green
} else {
    Write-Host "⚠️  未找到docker-compose文件，跳过容器停止" -ForegroundColor Yellow
}

# 2. 查找并停止Node.js进程
Write-Host "🎨 停止前端进程..." -ForegroundColor Cyan
$nodeProcesses = Get-Process node -ErrorAction SilentlyContinue | Where-Object {
    $_.Path -like "*banana-adventure*" -or 
    $_.MainWindowTitle -like "*vue*" -or 
    $_.MainWindowTitle -like "*vite*"
}

if ($nodeProcesses) {
    foreach ($process in $nodeProcesses) {
        Write-Host "   停止进程: $($process.Id) - $($process.ProcessName)" -ForegroundColor Gray
        Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
    }
    Write-Host "✅ 前端进程已停止" -ForegroundColor Green
} else {
    Write-Host "ℹ️  未找到前端进程" -ForegroundColor Gray
}

# 3. 查找并停止Python进程
Write-Host "🐍 停止后端进程..." -ForegroundColor Cyan
$pythonProcesses = Get-Process python -ErrorAction SilentlyContinue | Where-Object {
    $_.Path -like "*banana-adventure*" -or 
    $_.MainWindowTitle -like "*flask*"
}

if ($pythonProcesses) {
    foreach ($process in $pythonProcesses) {
        Write-Host "   停止进程: $($process.Id) - $($process.ProcessName)" -ForegroundColor Gray
        Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
    }
    Write-Host "✅ 后端进程已停止" -ForegroundColor Green
} else {
    Write-Host "ℹ️  未找到后端进程" -ForegroundColor Gray
}

# 4. 清理临时文件
Write-Host "🧹 清理临时文件..." -ForegroundColor Cyan

$tempFiles = @(
    "$env:TEMP\start_backend.ps1",
    "$env:TEMP\start_frontend.ps1",
    "$env:TEMP\banana_*.log"
)

foreach ($file in $tempFiles) {
    if (Test-Path $file) {
        Remove-Item -Path $file -Force -ErrorAction SilentlyContinue
        Write-Host "   删除: $file" -ForegroundColor Gray
    }
}

Write-Host "✅ 清理完成" -ForegroundColor Green

# 5. 显示端口状态
Write-Host ""
Write-Host "📡 端口状态检查:" -ForegroundColor Cyan

$ports = @(7474, 5000, 3000, 5432, 6379)
foreach ($port in $ports) {
    try {
        $connection = Test-NetConnection -ComputerName localhost -Port $port -WarningAction SilentlyContinue -ErrorAction SilentlyContinue
        if ($connection.TcpTestSucceeded) {
            Write-Host "  端口 $port: 🔴 仍被占用" -ForegroundColor Red
        } else {
            Write-Host "  端口 $port: ✅ 已释放" -ForegroundColor Green
        }
    } catch {
        Write-Host "  端口 $port: ✅ 已释放" -ForegroundColor Green
    }
}

Write-Host ""
Write-Host "✨ 所有服务已停止，开发环境清理完成！" -ForegroundColor Green
Write-Host "💡 提示: 要完全清理Docker资源，可运行 'docker system prune -f'" -ForegroundColor Cyan

# 暂停以便查看结果
Write-Host ""
Read-Host "按回车键退出..."