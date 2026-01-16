# ======================================
# Hephaestus Airport - Arret Global
# ======================================
# Ce script arrete tous les serveurs du projet

Write-Host "`n========================================" -ForegroundColor Red
Write-Host "HEPHAESTUS AIRPORT - ARRET" -ForegroundColor Red
Write-Host "========================================`n" -ForegroundColor Red

# ======================================
# 1. ARRETER LE BACKEND (Port 8000)
# ======================================
Write-Host "[1/2] Arret du Backend..." -ForegroundColor Yellow

$port8000 = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
if ($port8000) {
    foreach ($conn in $port8000) {
        Stop-Process -Id $conn.OwningProcess -Force -ErrorAction SilentlyContinue
        Write-Host "[OK] Backend arrete (PID: $($conn.OwningProcess))" -ForegroundColor Green
    }
} else {
    Write-Host "[INFO] Aucun processus sur le port 8000" -ForegroundColor Gray
}

# ======================================
# 2. ARRETER LE FRONTEND (Port 5173)
# ======================================
Write-Host "`n[2/2] Arret du Frontend..." -ForegroundColor Yellow

$port5173 = Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue
if ($port5173) {
    foreach ($conn in $port5173) {
        Stop-Process -Id $conn.OwningProcess -Force -ErrorAction SilentlyContinue
        Write-Host "[OK] Frontend arrete (PID: $($conn.OwningProcess))" -ForegroundColor Green
    }
} else {
    Write-Host "[INFO] Aucun processus sur le port 5173" -ForegroundColor Gray
}

# ======================================
# RESUME
# ======================================
Write-Host "`n========================================" -ForegroundColor Green
Write-Host "TOUS LES SERVEURS SONT ARRETES" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Green

Write-Host "Pour redemarrer:" -ForegroundColor Yellow
Write-Host "  .\start.ps1`n" -ForegroundColor White
