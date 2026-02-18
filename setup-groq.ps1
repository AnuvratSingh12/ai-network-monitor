# Quick Start with Groq - Setup Script
# This script helps you set up the network monitor with FREE Groq AI

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AI Network Monitor Quick Setup" -ForegroundColor Cyan
Write-Host "  Powered by Groq (FREE & FAST!)" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if .env already exists and has a key
$envExists = Test-Path ".env"
$hasGroqKey = $false

if ($envExists) {
    $envContent = Get-Content ".env" -Raw
    if ($envContent -match "LLM_API_KEY=gsk_[a-zA-Z0-9_]+") {
        $hasGroqKey = $true
        Write-Host "✓ Found existing Groq API key in .env" -ForegroundColor Green
    }
}

if (-not $hasGroqKey) {
    Write-Host "GROQ API KEY SETUP" -ForegroundColor Yellow
    Write-Host "==================" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Groq offers FREE, ultra-fast AI inference!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Step 1: Get your FREE Groq API key:" -ForegroundColor Cyan
    Write-Host "  1. Visit: https://console.groq.com/keys" -ForegroundColor White
    Write-Host "  2. Sign up (takes 30 seconds, no credit card)" -ForegroundColor White
    Write-Host "  3. Create a new API key" -ForegroundColor White
    Write-Host "  4. Copy the key (starts with 'gsk_')" -ForegroundColor White
    Write-Host ""
    Write-Host "Press any key to open Groq console in your browser..." -ForegroundColor Yellow
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    
    Start-Process "https://console.groq.com/keys"
    Start-Sleep -Seconds 2
    
    Write-Host ""
    Write-Host "Step 2: Enter your Groq API key:" -ForegroundColor Cyan
    Write-Host "(It should start with 'gsk_')" -ForegroundColor Gray
    $apiKey = Read-Host "Paste your Groq API key here"
    
    # Validate key format
    if ($apiKey -notmatch "^gsk_[a-zA-Z0-9_]+$") {
        Write-Host ""
        Write-Host "⚠ Warning: Key doesn't look like a Groq key (should start with 'gsk_')" -ForegroundColor Yellow
        Write-Host "Continuing anyway..." -ForegroundColor Yellow
        Start-Sleep -Seconds 2
    }
    
    # Update .env file
    if (Test-Path ".env") {
        $content = Get-Content ".env" -Raw
        $content = $content -replace "LLM_API_KEY=.*", "LLM_API_KEY=$apiKey"
        $content | Set-Content ".env" -NoNewline
    } else {
        Copy-Item ".env.example" ".env"
        $content = Get-Content ".env" -Raw
        $content = $content -replace "LLM_API_KEY=.*", "LLM_API_KEY=$apiKey"
        $content = $content -replace "LLM_PROVIDER=.*", "LLM_PROVIDER=groq"
        $content = $content -replace "LLM_MODEL=.*", "LLM_MODEL=llama-3.1-70b-versatile"
        $content | Set-Content ".env" -NoNewline
    }
    
    Write-Host ""
    Write-Host "✓ API key saved to .env file" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "CHECKING SYSTEM REQUIREMENTS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Docker
Write-Host "Checking Docker..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version 2>&1
    Write-Host "✓ Docker is installed: $dockerVersion" -ForegroundColor Green
    
    # Check if Docker Desktop is actually running
    $dockerPs = docker ps 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ Docker Desktop is not running" -ForegroundColor Red
        Write-Host ""
        Write-Host "Attempting to start Docker Desktop..." -ForegroundColor Yellow
        try {
            Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
            Write-Host "Waiting for Docker Desktop to start (this may take 30-60 seconds)..." -ForegroundColor Yellow
            
            $maxRetries = 30
            $retryCount = 0
            while ($retryCount -lt $maxRetries) {
                Start-Sleep -Seconds 2
                $dockerCheck = docker ps 2>&1
                if ($LASTEXITCODE -eq 0) {
                    Write-Host "✓ Docker Desktop is now running!" -ForegroundColor Green
                    break
                }
                $retryCount++
                Write-Host "." -NoNewline
            }
            
            if ($retryCount -eq $maxRetries) {
                Write-Host ""
                Write-Host "✗ Docker Desktop failed to start in time" -ForegroundColor Red
                Write-Host "Please start Docker Desktop manually and try again." -ForegroundColor Yellow
                Write-Host ""
                Write-Host "Press any key to exit..." -ForegroundColor Yellow
                $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
                exit 1
            }
        } catch {
            Write-Host ""
            Write-Host "✗ Could not start Docker Desktop automatically" -ForegroundColor Red
            Write-Host "Please start Docker Desktop manually and try again." -ForegroundColor Yellow
            Write-Host ""
            Write-Host "Press any key to exit..." -ForegroundColor Yellow
            $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
            exit 1
        }
    }
} catch {
    Write-Host "✗ Docker is not installed or not running" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Docker Desktop from:" -ForegroundColor Yellow
    Write-Host "https://www.docker.com/products/docker-desktop" -ForegroundColor White
    Write-Host ""
    Write-Host "Press any key to exit..." -ForegroundColor Yellow
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

# Check Docker Compose
Write-Host "Checking Docker Compose..." -ForegroundColor Yellow
try {
    $composeVersion = docker-compose --version 2>&1
    Write-Host "✓ Docker Compose is installed: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker Compose is not installed" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "STARTING SERVICES" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Building and starting Docker containers..." -ForegroundColor Yellow
Write-Host "(This may take a few minutes on first run)" -ForegroundColor Gray
Write-Host ""

docker-compose up -d --build

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "✓ SUCCESS! System is running!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "🌐 ACCESS POINTS:" -ForegroundColor Cyan
    Write-Host "  • Grafana Dashboard: http://localhost:3000" -ForegroundColor White
    Write-Host "    Login: admin / admin" -ForegroundColor Gray
    Write-Host ""
    Write-Host "  • Prometheus: http://localhost:9090" -ForegroundColor White
    Write-Host "  • Metrics API: http://localhost:8000/metrics" -ForegroundColor White
    Write-Host ""
    Write-Host "🔍 MONITORING:" -ForegroundColor Cyan
    Write-Host "  The system is now monitoring your network every 5 minutes" -ForegroundColor White
    Write-Host "  using FREE Groq AI for quality analysis!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📊 WHAT TO DO NEXT:" -ForegroundColor Cyan
    Write-Host "  1. Wait 1-2 minutes for first measurement" -ForegroundColor White
    Write-Host "  2. Open Grafana dashboard (will open automatically)" -ForegroundColor White
    Write-Host "  3. View real-time network metrics and AI analysis" -ForegroundColor White
    Write-Host ""
    Write-Host "🛠 USEFUL COMMANDS:" -ForegroundColor Cyan
    Write-Host "  • View logs:    docker-compose logs -f monitor" -ForegroundColor White
    Write-Host "  • Stop system:  docker-compose down" -ForegroundColor White
    Write-Host "  • Restart:      docker-compose restart" -ForegroundColor White
    Write-Host "  • Check status: docker-compose ps" -ForegroundColor White
    Write-Host ""
    Write-Host "📚 DOCUMENTATION:" -ForegroundColor Cyan
    Write-Host "  • Groq Setup Guide: GROQ_SETUP.md" -ForegroundColor White
    Write-Host "  • Full README: README.md" -ForegroundColor White
    Write-Host "  • Troubleshooting: TROUBLESHOOTING.md" -ForegroundColor White
    Write-Host ""
    Write-Host "Opening Grafana dashboard in 5 seconds..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
    Start-Process "http://localhost:3000"
    
    Write-Host ""
    Write-Host "Showing recent logs (Ctrl+C to stop):" -ForegroundColor Yellow
    Start-Sleep -Seconds 2
    docker-compose logs --tail=20 -f monitor
    
} else {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "✗ FAILED TO START" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Check the error messages above." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "  • Docker Desktop not running" -ForegroundColor White
    Write-Host "  • Port 3000, 8000, or 9090 already in use" -ForegroundColor White
    Write-Host "  • Invalid Groq API key" -ForegroundColor White
    Write-Host ""
    Write-Host "For help, see: TROUBLESHOOTING.md" -ForegroundColor White
    Write-Host ""
    Write-Host "Press any key to exit..." -ForegroundColor Yellow
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}
