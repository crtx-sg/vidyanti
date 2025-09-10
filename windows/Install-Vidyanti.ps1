# Vidyanti Windows PowerShell Installer
# Run with: powershell -ExecutionPolicy Bypass -File Install-Vidyanti.ps1

param(
    [switch]$SkipPython,
    [switch]$DevMode
)

Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "   Vidyanti - AI assisted tool for Teachers - PowerShell Installer" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
Write-Host "🔍 Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
    } else {
        throw "Python not found"
    }
} catch {
    if (-not $SkipPython) {
        Write-Host "❌ Python is not installed or not in PATH" -ForegroundColor Red
        Write-Host "Please install Python 3.8+ from https://python.org" -ForegroundColor Yellow
        Write-Host "Make sure to check 'Add Python to PATH' during installation" -ForegroundColor Yellow
        Read-Host "Press Enter to exit"
        exit 1
    }
}

# Check pip
Write-Host "🔍 Checking pip..." -ForegroundColor Yellow
try {
    $pipVersion = pip --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ pip found: $pipVersion" -ForegroundColor Green
    } else {
        throw "pip not found"
    }
} catch {
    Write-Host "❌ pip is not available" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Create virtual environment
Write-Host ""
Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
try {
    python -m venv vidyanti_env
    Write-Host "✅ Virtual environment created" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to create virtual environment" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Activate virtual environment and install packages
Write-Host ""
Write-Host "📚 Installing required packages..." -ForegroundColor Yellow
Write-Host "This may take several minutes..." -ForegroundColor Gray

try {
    # Activate environment and install
    & ".\vidyanti_env\Scripts\Activate.ps1"
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    
    Write-Host "✅ Packages installed successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install packages" -ForegroundColor Red
    Write-Host "Error: $_" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Initialize database
Write-Host ""
Write-Host "🗃️ Initializing database..." -ForegroundColor Yellow
try {
    python database.py
    Write-Host "✅ Database initialized" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to initialize database" -ForegroundColor Red
}

# Create startup script
Write-Host ""
Write-Host "📝 Creating startup script..." -ForegroundColor Yellow

$startupScript = @'
@echo off
call vidyanti_env\Scripts\activate.bat
echo ================================================================
echo    🧠 Vidyanti - AI assisted tool for Teachers
echo ================================================================
echo Starting application...
echo The application will open in your browser automatically.
echo To stop, close this window or press Ctrl+C
echo ================================================================
python launcher.py
pause
'@

$startupScript | Out-File -FilePath "Start_Vidyanti.bat" -Encoding ASCII

# Create PowerShell startup script as well
$psStartupScript = @'
# Vidyanti Startup Script
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "   🧠 Vidyanti - AI assisted tool for Teachers" -ForegroundColor Cyan  
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "Starting application..." -ForegroundColor Yellow
Write-Host "The application will open in your browser automatically." -ForegroundColor Gray
Write-Host "To stop, close this window or press Ctrl+C" -ForegroundColor Gray
Write-Host "================================================================" -ForegroundColor Cyan

& ".\vidyanti_env\Scripts\Activate.ps1"
python launcher.py
Read-Host "Press Enter to exit"
'@

$psStartupScript | Out-File -FilePath "Start_Vidyanti.ps1" -Encoding UTF8

Write-Host "✅ Startup scripts created" -ForegroundColor Green

Write-Host ""
Write-Host "================================================================" -ForegroundColor Green
Write-Host "✅ Installation completed successfully!" -ForegroundColor Green  
Write-Host "================================================================" -ForegroundColor Green
Write-Host ""
Write-Host "To start Vidyanti:" -ForegroundColor Yellow
Write-Host "  • Double-click 'Start_Vidyanti.bat'" -ForegroundColor White
Write-Host "  • OR run: powershell -File Start_Vidyanti.ps1" -ForegroundColor White
Write-Host ""
Write-Host "The application will open in your web browser automatically." -ForegroundColor Gray
Write-Host "Create an account or login to get started!" -ForegroundColor Gray
Write-Host ""
Write-Host "To uninstall: Delete this entire folder" -ForegroundColor Gray
Write-Host "================================================================" -ForegroundColor Green

# Ask if user wants to start now
$startNow = Read-Host "Do you want to start Vidyanti now? (y/n)"
if ($startNow -eq 'y' -or $startNow -eq 'Y') {
    Write-Host ""
    Write-Host "🚀 Starting Vidyanti..." -ForegroundColor Green
    Start-Process "Start_Vidyanti.bat"
} else {
    Write-Host ""
    Write-Host "You can start Vidyanti later using the startup scripts." -ForegroundColor Gray
}