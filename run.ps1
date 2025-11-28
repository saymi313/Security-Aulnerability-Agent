# Security Vulnerability Agent - Startup Script for Windows
# This script sets up and runs the SVA agent

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Security Vulnerability Agent (SVA) - Startup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.8+ from python.org" -ForegroundColor Red
    exit 1
}

# Check if virtual environment exists
if (-Not (Test-Path "venv")) {
    Write-Host ""
    Write-Host "Virtual environment not found. Creating..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Check if dependencies are installed
Write-Host ""
Write-Host "Checking dependencies..." -ForegroundColor Yellow
$pipList = pip list --format=freeze
if ($pipList -match "fastapi") {
    Write-Host "✓ Dependencies already installed" -ForegroundColor Green
} else {
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt
    Write-Host "✓ Dependencies installed" -ForegroundColor Green
}

# Ensure directories exist
Write-Host ""
Write-Host "Checking directories..." -ForegroundColor Yellow
if (-Not (Test-Path "reports")) {
    New-Item -ItemType Directory -Path "reports" | Out-Null
    Write-Host "✓ Created reports directory" -ForegroundColor Green
}
if (-Not (Test-Path "ltm")) {
    New-Item -ItemType Directory -Path "ltm" | Out-Null
    Write-Host "✓ Created ltm directory" -ForegroundColor Green
}

# Initialize cache if needed
if (-Not (Test-Path "ltm\cache.json")) {
    "[]" | Out-File -FilePath "ltm\cache.json" -Encoding utf8
    Write-Host "✓ Initialized LTM cache" -ForegroundColor Green
}

# Start the agent
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Starting Security Vulnerability Agent..." -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Agent will be available at: http://localhost:8000" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop the agent" -ForegroundColor Yellow
Write-Host ""

python main.py

