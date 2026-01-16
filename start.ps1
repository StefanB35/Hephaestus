# ======================================
# Hephaestus Airport - Lanceur Global  
# ======================================
# Ce script lance le backend et le frontend dans des terminaux separes

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "HEPHAESTUS AIRPORT - DEMARRAGE" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Chemin du projet
$ProjectRoot = $PSScriptRoot
$BackendPath = Join-Path $ProjectRoot "backend"
$FrontendPath = Join-Path $ProjectRoot "frontend"

# ======================================
# 1. LANCER LE BACKEND
# ======================================
Write-Host "[1/2] Lancement du Backend..." -ForegroundColor Yellow

$pythonExe = $null
if (Test-Path (Join-Path $BackendPath "venv\Scripts\python.exe")) {
    $pythonExe = Join-Path $BackendPath "venv\Scripts\python.exe"
} elseif (Test-Path (Join-Path $BackendPath ".venv\Scripts\python.exe")) {
    $pythonExe = Join-Path $BackendPath ".venv\Scripts\python.exe"
} else {
    Write-Host "[ERROR] Environnement virtuel Python non trouve!" -ForegroundColor Red
    Write-Host "Executez: cd backend && python -m venv venv && .\venv\Scripts\activate && pip install -r requirements.txt" -ForegroundColor Yellow
    exit 1
}

# Lancer le backend dans une nouvelle fenetre
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$BackendPath'; & '$pythonExe' -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
Write-Host "[OK] Backend demarre dans une nouvelle fenetre" -ForegroundColor Green
Write-Host "     URL: http://localhost:8000" -ForegroundColor Cyan

# ======================================
# 2. LANCER LE FRONTEND
# ======================================
Write-Host "`n[2/2] Lancement du Frontend..." -ForegroundColor Yellow

if (-not (Test-Path (Join-Path $FrontendPath "node_modules"))) {
    Write-Host "[WARN] node_modules non trouve!" -ForegroundColor Yellow
    Write-Host "Executez: cd frontend && npm install" -ForegroundColor Yellow
}

# Lancer le frontend dans une nouvelle fenetre
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$FrontendPath'; npm run dev"
Write-Host "[OK] Frontend demarre dans une nouvelle fenetre" -ForegroundColor Green
Write-Host "     URL: http://localhost:5173" -ForegroundColor Cyan

# ======================================
# RESUME
# ======================================
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "TOUS LES SERVEURS SONT DEMARRES" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan

Write-Host "Services actifs:" -ForegroundColor Yellow
Write-Host "  Backend  : http://localhost:8000" -ForegroundColor White
Write-Host "  Frontend : http://localhost:5173" -ForegroundColor White
Write-Host "  API Docs : http://localhost:8000/docs" -ForegroundColor White

Write-Host "`nPour arreter les serveurs:" -ForegroundColor Yellow
Write-Host "  Fermez les fenetres PowerShell ouvertes" -ForegroundColor White
Write-Host "  Ou utilisez: .\stop.ps1`n" -ForegroundColor White
