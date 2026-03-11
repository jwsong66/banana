try {
    $login = Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/auth/login' -Body (ConvertTo-Json @{username='admin';password='admin123'}) -ContentType 'application/json'
    $token = $login.token
    Write-Output '=== POST /api/game/levels/1/submit ==='
    $payload = @{ answers = @(@{ question_id = '1-1'; answer = 'Hominidae' }) }
    Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/game/levels/1/submit' -Headers @{ Authorization = "Bearer $token" } -Body (ConvertTo-Json $payload) -ContentType 'application/json' | ConvertTo-Json -Depth 5
} catch {
    Write-Error $_.Exception.Message
}
