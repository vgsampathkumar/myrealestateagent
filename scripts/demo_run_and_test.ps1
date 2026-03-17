#!/usr/bin/env powershell
Write-Host "Demo: start uvicorn in background, register, login, call /me"

$ghPython = (Get-Command python -ErrorAction SilentlyContinue)
if (-not $ghPython) { Write-Host "python not found in PATH"; exit 1 }

# Start uvicorn in a background terminal
Write-Host "Starting uvicorn..."
$server = Start-Process -FilePath python -ArgumentList '-m', 'uvicorn', 'backend.auth.app:app', '--host', '127.0.0.1', '--port', '8000' -PassThru
Start-Sleep -Seconds 1

try {
    Write-Host "Registering demo user..."
    $regBody = @{ username = 'demo'; password = 'P@ssw0rd' } | ConvertTo-Json
    $reg = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/register' -Method Post -Body $regBody -ContentType 'application/json'
    Write-Host "REGISTER RESPONSE:"; $reg | ConvertTo-Json | Write-Host

    Write-Host "Logging in demo user..."
    $loginBody = @{ username = 'demo'; password = 'P@ssw0rd' } | ConvertTo-Json
    $login = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/login' -Method Post -Body $loginBody -ContentType 'application/json'
    Write-Host "LOGIN RESPONSE:"; $login | ConvertTo-Json | Write-Host

    $token = $login.access_token
    if (-not $token) { Throw "No token returned" }

    Write-Host "Calling /me with token..."
    $me = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/me' -Method Get -Headers @{ Authorization = "Bearer $token" }
    Write-Host "ME RESPONSE:"; $me | ConvertTo-Json | Write-Host

}
catch {
    Write-Host "Demo error:" $_.Exception.Message -ForegroundColor Red
}
finally {
    Write-Host "Stopping uvicorn (PID $($server.Id))"
    try { Stop-Process -Id $server.Id -ErrorAction SilentlyContinue } catch {}
}

Write-Host "Demo complete."
