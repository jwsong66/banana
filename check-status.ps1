# ============================================
# 服务状态检查脚本
# ============================================

Write-Host "🔍 香蕉大冒险服务状态检查" -ForegroundColor Cyan
Write-Host "=" * 40

# 检查Docker容器
Write-Host "🐳 Docker容器状态:" -ForegroundColor Yellow
docker ps --filter "name=banana" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

Write-Host ""

# 检查进程
Write-Host "🖥️  进程状态:" -ForegroundColor Yellow

# Python进程
$pythonProcs = Get-Process python -ErrorAction SilentlyContinue | Where-Object {
    $_.MainWindowTitle -like "*flask*" -or $_.Path -like "*banana*"
}
Write-Host "  Python后端: $(if($pythonProcs){'✅ 运行中'}else{'❌ 未运行'})" -ForegroundColor $(if($pythonProcs){'Green'}else{'Red'})

# Node进程
$nodeProcs = Get-Process node -ErrorAction SilentlyContinue | Where-Object {
    $_.MainWindowTitle -like "*vue*" -or $_.MainWindowTitle -like "*vite*"
}
Write-Host "  Node.js前端: $(if($nodeProcs){'✅ 运行中'}else{'❌ 未运行'})" -ForegroundColor $(if($nodeProcs){'Green'}else{'Red'})

Write-Host ""

# 检查端口
Write-Host "📡 端口占用情况:" -ForegroundColor Yellow

$services = @{
    7474 = "Neo4j";
    5000 = "后端API"; 
    3000 = "前端开发";
    5432 = "PostgreSQL";
    6379 = "Redis";
    8080 = "Adminer"
}

foreach ($port in $services.Keys | Sort-Object) {
    try {
        $test = Test-NetConnection -ComputerName localhost -Port $port -WarningAction SilentlyContinue -ErrorAction SilentlyContinue
        if ($test.TcpTestSucceeded) {
            Write-Host "  端口 $port ($($services[$port])): ✅ 已占用" -ForegroundColor Green
        } else {
            Write-Host "  端口 $port ($($services[$port])): ❌ 未占用" -ForegroundColor Red
        }
    } catch {
        Write-Host "  端口 $port ($($services[$port])): ❌ 未占用" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "📊 系统资源:" -ForegroundColor Yellow
Get-Counter '\Processor(_Total)\% Processor Time' -SampleInterval 1 -MaxSamples 3 | ForEach-Object {
    $cpu = [math]::Round($_.CounterSamples.CookedValue, 1)
    Write-Host "  CPU使用率: ${cpu}%" -ForegroundColor $(if($cpu -gt 80){'Red'}elseif($cpu -gt 50){'Yellow'}else{'Green'})
}

$memory = Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize, FreePhysicalMemory
$usedMemory = ($memory.TotalVisibleMemorySize - $memory.FreePhysicalMemory) / 1MB
$totalMemory = $memory.TotalVisibleMemorySize / 1MB
$memoryPercent = [math]::Round(($usedMemory / $totalMemory) * 100, 1)

Write-Host "  内存使用: ${usedMemory:F1}GB / ${totalMemory:F1}GB ($memoryPercent%)" -ForegroundColor $(if($memoryPercent -gt 80){'Red'}elseif($memoryPercent -gt 60){'Yellow'}else{'Green'})