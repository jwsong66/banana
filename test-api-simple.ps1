# Banana Adventure - API Test Script

Write-Host "============================================================"
Write-Host "Banana Adventure - API Testing"
Write-Host "============================================================"

# 1. Test Login
Write-Host "`nTest 1: User Login"
try {
    $body = @{
        username = 'admin'
        password = 'admin123'
    } | ConvertTo-Json
    
    $response = Invoke-RestMethod -Uri 'http://localhost:5000/api/auth/login' `
        -Method POST -ContentType 'application/json' -Body $body
    
    Write-Host "[OK] Login successful!"
    Write-Host "  Username: $($response.user_info.username)"
    Write-Host "  Nickname: $($response.user_info.nickname)"
    Write-Host "  Coins: $($response.user_info.banana_coins)"
    Write-Host "  Level: $($response.user_info.level)"
    
    $global:token = $response.token
    $global:headers = @{ Authorization = "Bearer $token" }
}
catch {
    Write-Host "[FAIL] Login failed: $($_.Exception.Message)"
    exit
}

# 2. Test Get Levels
Write-Host "`nTest 2: Get Levels List"
try {
    $levels = Invoke-RestMethod -Uri 'http://localhost:5000/api/levels' -Headers $headers
    Write-Host "[OK] Got $($levels.Count) levels"
    
    foreach ($level in $levels) {
        Write-Host "  Level$($level.level_number): $($level.title) - $($level.status)"
    }
}
catch {
    Write-Host "[FAIL] Get levels failed: $($_.Exception.Message)"
}

# 3. Test Get Level Detail
Write-Host "`nTest 3: Get Level 1 Detail"
try {
    $levelDetail = Invoke-RestMethod -Uri 'http://localhost:5000/api/levels/1' -Headers $headers
    Write-Host "[OK] Got level detail"
    Write-Host "  Title: $($levelDetail.title)"
    Write-Host "  Description: $($levelDetail.description)"
    Write-Host "  Questions: $($levelDetail.total_questions)"
}
catch {
    Write-Host "[FAIL] Get level detail failed: $($_.Exception.Message)"
}

# 4. Test Start Level
Write-Host "`nTest 4: Start Level 1"
try {
    $startResult = Invoke-RestMethod -Uri 'http://localhost:5000/api/levels/1/start' `
        -Method POST -Headers $headers
    Write-Host "[OK] $($startResult.message)"
}
catch {
    Write-Host "[WARN] $($_.Exception.Message)"
}

# 5. Test Submit Answer
Write-Host "`nTest 5: Submit Answer"
try {
    $answerBody = @{
        answer = 'Bai E Ji Wan Qi'
        time_spent = 30
    } | ConvertTo-Json
    
    $answerResult = Invoke-RestMethod -Uri 'http://localhost:5000/api/questions/1/answer' `
        -Method POST -ContentType 'application/json' -Body $answerBody -Headers $headers
    
    if ($answerResult.is_correct) {
        Write-Host "[OK] Correct! Got $($answerResult.points_earned) coins"
    } else {
        Write-Host "[FAIL] Wrong answer"
        Write-Host "  Correct: $($answerResult.correct_answer)"
    }
}
catch {
    Write-Host "[FAIL] Submit answer failed: $($_.Exception.Message)"
}

# 6. Test Get User Stats
Write-Host "`nTest 6: Get User Stats"
try {
    $stats = Invoke-RestMethod -Uri 'http://localhost:5000/api/users/stats' -Headers $headers
    Write-Host "[OK] Got user stats"
    Write-Host "  Coins: $($stats.banana_coins)"
    Write-Host "  Completed Levels: $($stats.levels_completed)"
    Write-Host "  Total Answers: $($stats.total_answers)"
    Write-Host "  Accuracy: $($stats.accuracy_rate)%"
    Write-Host "  Badges: $($stats.badges_earned)"
}
catch {
    Write-Host "[FAIL] Get stats failed: $($_.Exception.Message)"
}

# 7. Test Get Shop Avatars
Write-Host "`nTest 7: Get Shop Avatars"
try {
    $avatars = Invoke-RestMethod -Uri 'http://localhost:5000/api/shop/avatars' -Headers $headers
    Write-Host "[OK] Got $($avatars.Count) avatars"
    
    foreach ($avatar in $avatars | Select-Object -First 5) {
        Write-Host "  $($avatar.name) - Price: $($avatar.price)"
    }
}
catch {
    Write-Host "[FAIL] Get avatars failed: $($_.Exception.Message)"
}

# 8. Test Get Badges
Write-Host "`nTest 8: Get Badges List"
try {
    $badges = Invoke-RestMethod -Uri 'http://localhost:5000/api/badges' -Headers $headers
    Write-Host "[OK] Got $($badges.Count) badges"
    
    foreach ($badge in $badges) {
        Write-Host "  $($badge.name) - $($badge.description)"
    }
}
catch {
    Write-Host "[FAIL] Get badges failed: $($_.Exception.Message)"
}

Write-Host "`n============================================================"
Write-Host "Test Complete!"
Write-Host "============================================================"
Write-Host ""
Write-Host "Backend: http://localhost:5000"
Write-Host "Database: backend/banana_adventure_game.db"
Write-Host "Guide: GAME_SYSTEM_GUIDE.md"
Write-Host ""
