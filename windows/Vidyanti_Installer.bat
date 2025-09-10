@echo off
echo ================================================================
echo    🧠 Vidyanti - AI assisted tool for Teachers - Windows Installer
echo ================================================================
echo.
echo Welcome to Vidyanti Setup!
echo This installer will set up Vidyanti on your Windows system.
echo.

REM Check if Python is installed
echo 🔍 Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python 3.8 or higher from https://python.org
    echo ⚠️ IMPORTANT: Check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo ✅ Python found
python --version

REM Check if pip is available
echo 🔍 Checking pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: pip is not available
    echo Please ensure pip is installed with Python
    pause
    exit /b 1
)

echo ✅ pip found

REM Check for existing installation
if exist "vidyanti_env" (
    echo.
    echo ⚠️ Existing installation detected!
    set /p reinstall=Do you want to reinstall? This will remove existing data. (y/n): 
    if /i "!reinstall!"=="y" (
        echo 🗑️ Removing existing installation...
        rmdir /s /q vidyanti_env
    ) else (
        echo Installation cancelled.
        pause
        exit /b 0
    )
)

REM Create virtual environment
echo.
echo 📦 Creating virtual environment...
python -m venv vidyanti_env
if errorlevel 1 (
    echo ❌ ERROR: Failed to create virtual environment
    echo This may be due to permissions or antivirus software
    echo Try running this installer as Administrator
    pause
    exit /b 1
)

REM Activate virtual environment
echo ✅ Activating virtual environment...
call vidyanti_env\Scripts\activate.bat

REM Upgrade pip
echo.
echo 🔧 Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo.
echo 📚 Installing required packages...
echo This may take several minutes, please be patient...
echo Installing core dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ ERROR: Failed to install core requirements
    echo.
    echo Troubleshooting suggestions:
    echo - Check your internet connection
    echo - Try running as Administrator
    echo - Disable antivirus temporarily
    pause
    exit /b 1
)

REM Install optional WeasyPrint for PDF generation
echo.
echo 🔧 Installing PDF generation support (WeasyPrint)...
echo This enables direct PDF download functionality...
pip install weasyprint
if errorlevel 1 (
    echo ⚠️ Warning: WeasyPrint installation failed
    echo PDF generation will fallback to HTML download
    echo You can install it later with: pip install weasyprint
)

REM Initialize database
echo.
echo 🗃️  Initializing database...
python database.py

REM Create launcher.py if it doesn't exist
echo.
echo 📝 Creating application launcher...
if not exist launcher.py (
    (
    echo import streamlit.web.cli as stcli
    echo import sys
    echo import webbrowser
    echo import time
    echo import threading
    echo.
    echo def open_browser():
    echo     time.sleep(3)
    echo     webbrowser.open('http://localhost:8501'^^^)
    echo.
    echo if __name__ == '__main__':
    echo     threading.Thread(target=open_browser^^^).start()
    echo     sys.argv = ["streamlit", "run", "app.py", "--server.port=8501", "--server.headless=true"]
    echo     sys.exit(stcli.main())
    ) > launcher.py
    echo ✅ Launcher created
) else (
    echo ✅ Launcher already exists
)

REM Create startup script
echo.
echo 📝 Creating startup script...
(
echo @echo off
echo setlocal EnableDelayedExpansion
echo call vidyanti_env\Scripts\activate.bat
echo echo ================================================================
echo echo    🧠 Vidyanti - AI assisted tool for Teachers
echo echo ================================================================
echo echo.
echo echo 🚀 Starting application...
echo echo 🌐 Opening in your default web browser at: http://localhost:8501
echo echo.
echo echo Features available:
echo echo   • 📚 Knowledge Base - Upload PDFs, manage content
echo echo   • 📝 Templates - Create and save question paper templates  
echo echo   • ✍️ Question Paper Editor - Rich text editor with live preview
echo echo   • 🤖 AI Writing Assistant - AI-powered content generation
echo echo   • ⚙️ Settings - Customize your experience
echo echo.
echo echo To stop the application: Close this window or press Ctrl+C
echo echo ================================================================
echo echo.
echo python launcher.py
echo echo.
echo echo 👋 Thanks for using Vidyanti!
echo pause
) > Start_Vidyanti.bat

REM Create desktop shortcut helper
echo.
echo 📝 Creating shortcut helper...
(
echo @echo off
echo echo Creating desktop shortcut for Vidyanti...
echo set SCRIPT=%%TEMP%%\%%RANDOM%%-%%RANDOM%%-%%RANDOM%%-%%RANDOM%%.vbs
echo echo Set oWS = WScript.CreateObject("WScript.Shell"^^^) ^^^> "%%SCRIPT%%"
echo echo sLinkFile = "%%USERPROFILE%%\Desktop\Vidyanti.lnk" ^^^>^^^> "%%SCRIPT%%"
echo echo Set oLink = oWS.CreateShortcut(sLinkFile^^^) ^^^>^^^> "%%SCRIPT%%"
echo echo oLink.TargetPath = "%%~dp0Start_Vidyanti.bat" ^^^>^^^> "%%SCRIPT%%"
echo echo oLink.WorkingDirectory = "%%~dp0" ^^^>^^^> "%%SCRIPT%%"
echo echo oLink.IconLocation = "%%~dp0vidyanti_env\Scripts\python.exe" ^^^>^^^> "%%SCRIPT%%"
echo echo oLink.Description = "Vidyanti - AI assisted tool for Teachers" ^^^>^^^> "%%SCRIPT%%"
echo echo oLink.Save ^^^>^^^> "%%SCRIPT%%"
echo cscript /nologo "%%SCRIPT%%"
echo del "%%SCRIPT%%"
echo echo Desktop shortcut created successfully!
echo pause
) > Create_Desktop_Shortcut.bat

echo.
echo ================================================================
echo ✅ Installation completed successfully!
echo ================================================================
echo.
echo 🎉 Vidyanti is now ready to use!
echo.
echo 📖 Quick Start Guide:
echo   1. Double-click "Start_Vidyanti.bat" to launch
echo   2. Create your account (first time only)
echo   3. Upload PDFs to Knowledge Base
echo   4. Create templates for reuse
echo   5. Generate professional question papers
echo.
echo 🔧 Additional Options:
echo   • Run "Create_Desktop_Shortcut.bat" for desktop shortcut
echo   • Check README_WINDOWS.md for detailed documentation
echo.
echo 🗑️ To uninstall: Delete this entire folder
echo.
echo ================================================================
echo.

REM Ask if user wants to start now
set /p start_now=🚀 Do you want to start Vidyanti now? (y/n): 
if /i "%start_now%"=="y" (
    echo.
    echo 🌟 Launching Vidyanti...
    call Start_Vidyanti.bat
) else (
    echo.
    echo 💡 You can start Vidyanti anytime by double-clicking "Start_Vidyanti.bat"
    echo.
    set /p shortcut=📌 Create desktop shortcut? (y/n): 
    if /i "!shortcut!"=="y" (
        call Create_Desktop_Shortcut.bat
    )
    echo.
    echo 🎓 Happy teaching with Vidyanti!
    pause
)