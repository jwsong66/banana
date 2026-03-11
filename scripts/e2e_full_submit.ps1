try {
    $login = Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/auth/login' -Body (ConvertTo-Json @{username='admin';password='admin123'}) -ContentType 'application/json'
    $token = $login.token
    Write-Output '=== BEFORE USER DATA ==='
    (Get-Content .\users.json -ErrorAction SilentlyContinue) | Write-Output

    Write-Output '=== SUBMIT FULL LEVEL 1 (ALL CORRECT) ==='
    $payload = @{ answers = @(
        @{ question_id = '1-1'; answer = 'Hominidae' },
        @{ question_id = '1-2'; answer = 'true' }
    ) }
    Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/game/levels/1/submit' -Headers @{ Authorization = "Bearer $token" } -Body (ConvertTo-Json $payload) -ContentType 'application/json' | ConvertTo-Json -Depth 5

    Write-Output '=== CALL COMPLETE ==='
    Invoke-RestMethod -Method Post -Uri 'http://localhost:5000/api/game/levels/1/complete' -Headers @{ Authorization = "Bearer $token" } -ContentType 'application/json' | ConvertTo-Json -Depth 5

    Start-Sleep -Seconds 1
    Write-Output '=== AFTER USER DATA ==='
    (Get-Content .\users.json -ErrorAction SilentlyContinue) | Write-Output
} catch {
    Write-Error $_.Exception.Message
}
