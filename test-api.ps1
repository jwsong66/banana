# 🍌 香蕉大冒险 - API 测试脚本

Write-Host "="*60
Write-Host "🍌 香蕉大冒险 - 完整系统测试"
Write-Host "="*60

# 1. 测试登录
Write-Host "`n📝 测试 1: 用户登录" -ForegroundColor Cyan
try {
    $body = @{
        username = 'admin'
        password = 'admin123'
    } | ConvertTo-Json
    
    $response = Invoke-RestMethod -Uri 'http://localhost:5000/api/auth/login' `
        -Method POST -ContentType 'application/json' -Body $body
    
    Write-Host "✅ 登录成功！" -ForegroundColor Green
    Write-Host "   用户名: $($response.user_info.username)"
    Write-Host "   昵称: $($response.user_info.nickname)"
    Write-Host "   香蕉币: 🍌$($response.user_info.banana_coins)"
    Write-Host "   等级: Lv.$($response.user_info.level)"
    
    $global:token = $response.token
    $global:headers = @{ Authorization = "Bearer $token" }
}
catch {
    Write-Host "❌ 登录失败: $($_.Exception.Message)" -ForegroundColor Red
    exit
}

# 2. 测试获取关卡列表
Write-Host "`n📝 测试 2: 获取关卡列表" -ForegroundColor Cyan
try {
    $levels = Invoke-RestMethod -Uri 'http://localhost:5000/api/levels' -Headers $headers
    Write-Host "✅ 获取成功！共 $($levels.Count) 个关卡" -ForegroundColor Green
    
    foreach ($level in $levels) {
        $statusIcon = switch ($level.status) {
            'locked' { '🔒' }
            'unlocked' { '✨' }
            'in_progress' { '🎮' }
            'completed' { '✅' }
            default { '❓' }
        }
        Write-Host "   $statusIcon 关卡$($level.level_number): $($level.title) - $($level.difficulty) - 奖励🍌$($level.reward_coins)"
    }
}
catch {
    Write-Host "❌ 获取失败: $($_.Exception.Message)" -ForegroundColor Red
}

# 3. 测试获取第一关详情
Write-Host "`n📝 测试 3: 获取第一关详情" -ForegroundColor Cyan
try {
    $levelDetail = Invoke-RestMethod -Uri 'http://localhost:5000/api/levels/1' -Headers $headers
    Write-Host "✅ 获取成功！" -ForegroundColor Green
    Write-Host "   关卡: $($levelDetail.title)"
    Write-Host "   描述: $($levelDetail.description)"
    Write-Host "   题目数: $($levelDetail.total_questions)"
    
    if ($levelDetail.questions) {
        Write-Host "`n   题目列表:"
        for ($i = 0; $i -lt [Math]::Min(3, $levelDetail.questions.Count); $i++) {
            $q = $levelDetail.questions[$i]
            Write-Host "     $($i+1). [$($q.type)] $($q.text) ($($q.points)分)"
        }
    }
}
catch {
    Write-Host "❌ 获取失败: $($_.Exception.Message)" -ForegroundColor Red
}

# 4. 测试开始关卡
Write-Host "`n📝 测试 4: 开始第一关" -ForegroundColor Cyan
try {
    $startResult = Invoke-RestMethod -Uri 'http://localhost:5000/api/levels/1/start' `
        -Method POST -Headers $headers
    Write-Host "✅ $($startResult.message)" -ForegroundColor Green
}
catch {
    Write-Host "⚠️ $($_.Exception.Message)" -ForegroundColor Yellow
}

# 5. 测试答题
Write-Host "`n📝 测试 5: 提交第一题答案" -ForegroundColor Cyan
try {
    $answerBody = @{
        answer = '白垩纪晚期'
        time_spent = 30
    } | ConvertTo-Json
    
    $answerResult = Invoke-RestMethod -Uri 'http://localhost:5000/api/questions/1/answer' `
        -Method POST -ContentType 'application/json' -Body $answerBody -Headers $headers
    
    if ($answerResult.is_correct) {
        Write-Host "✅ 回答正确！获得 🍌$($answerResult.points_earned)" -ForegroundColor Green
    } else {
        Write-Host "❌ 回答错误" -ForegroundColor Red
        Write-Host "   正确答案: $($answerResult.correct_answer)"
    }
    Write-Host "   解释: $($answerResult.explanation)"
}
catch {
    Write-Host "❌ 提交失败: $($_.Exception.Message)" -ForegroundColor Red
}

# 6. 测试获取用户统计
Write-Host "`n📝 测试 6: 获取用户统计" -ForegroundColor Cyan
try {
    $stats = Invoke-RestMethod -Uri 'http://localhost:5000/api/users/stats' -Headers $headers
    Write-Host "✅ 获取成功！" -ForegroundColor Green
    Write-Host "   香蕉币: 🍌$($stats.banana_coins)"
    Write-Host "   已完成关卡: $($stats.levels_completed)"
    Write-Host "   总答题数: $($stats.total_answers)"
    Write-Host "   正确率: $($stats.accuracy_rate)%"
    Write-Host "   已获勋章: $($stats.badges_earned)"
}
catch {
    Write-Host "❌ 获取失败: $($_.Exception.Message)" -ForegroundColor Red
}

# 7. 测试获取头像商店
Write-Host "`n📝 测试 7: 获取头像商店" -ForegroundColor Cyan
try {
    $avatars = Invoke-RestMethod -Uri 'http://localhost:5000/api/shop/avatars' -Headers $headers
    Write-Host "✅ 获取成功！共 $($avatars.Count) 个头像" -ForegroundColor Green
    
    foreach ($avatar in $avatars | Select-Object -First 5) {
        $rarityIcon = switch ($avatar.rarity) {
            'common' { '⚪' }
            'uncommon' { '🟢' }
            'rare' { '🔵' }
            'epic' { '🟣' }
            'legendary' { '🟡' }
            default { '⚪' }
        }
        Write-Host "   $rarityIcon $($avatar.name) - 🍌$($avatar.price)"
    }
}
catch {
    Write-Host "❌ 获取失败: $($_.Exception.Message)" -ForegroundColor Red
}

# 8. 测试获取勋章列表
Write-Host "`n📝 测试 8: 获取勋章列表" -ForegroundColor Cyan
try {
    $badges = Invoke-RestMethod -Uri 'http://localhost:5000/api/badges' -Headers $headers
    Write-Host "✅ 获取成功！共 $($badges.Count) 个勋章" -ForegroundColor Green
    
    foreach ($badge in $badges) {
        $rarityIcon = switch ($badge.rarity) {
            'bronze' { '🥉' }
            'silver' { '🥈' }
            'gold' { '🥇' }
            'diamond' { '💎' }
            default { '🏅' }
        }
        Write-Host "   $rarityIcon $($badge.name) - $($badge.description)"
    }
}
catch {
    Write-Host "❌ 获取失败: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n" + "="*60
Write-Host "🎉 测试完成！" -ForegroundColor Green
Write-Host "="*60

Write-Host "`n💡 提示:"
Write-Host "   - 后端运行在: http://localhost:5000"
Write-Host "   - 数据库位置: backend/banana_adventure_game.db"
Write-Host "   - 查看完整文档: GAME_SYSTEM_GUIDE.md"
Write-Host ""
