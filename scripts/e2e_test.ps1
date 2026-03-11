try {
    $login = Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/auth/login' -Body (ConvertTo-Json @{username='admin';password='admin123'}) -ContentType 'application/json'
    Write-Output '=== LOGIN RESPONSE ==='
    $login | ConvertTo-Json -Depth 5
    $token = $login.token
    Write-Output "=== TOKEN ==="
    Write-Output $token

    Write-Output '=== GET /api/game/levels ==='
    Invoke-RestMethod -Uri 'http://localhost:5000/api/game/levels' -Headers @{ Authorization = "Bearer $token" } | ConvertTo-Json -Depth 5

    Write-Output '=== GET /api/game/levels/1 ==='
    Invoke-RestMethod -Uri 'http://localhost:5000/api/game/levels/1' -Headers @{ Authorization = "Bearer $token" } | ConvertTo-Json -Depth 5

    Write-Output '=== POST /api/questions/1/answer ==='
    $ans = Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/questions/1/answer' -Headers @{ Authorization = "Bearer $token" } -Body (ConvertTo-Json @{answer='A'; time_spent=5}) -ContentType 'application/json'
    $ans | ConvertTo-Json -Depth 5
} catch {
    Write-Error $_.Exception.Message
}
