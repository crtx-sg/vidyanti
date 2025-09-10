@echo off
echo ================================================================
echo    Creating Vidyanti Distribution Package
echo ================================================================
echo.

REM Create distribution folder
if exist "Vidyanti_Distribution" (
    echo Removing old distribution...
    rmdir /s /q "Vidyanti_Distribution"
)

echo 📁 Creating distribution folder...
mkdir Vidyanti_Distribution

REM Copy core files
echo 📋 Copying core application files...
copy "*.py" "Vidyanti_Distribution\"
copy "requirements.txt" "Vidyanti_Distribution\"
copy "*.bat" "Vidyanti_Distribution\"
copy "*.md" "Vidyanti_Distribution\"

REM Copy pages folder
echo 📂 Copying pages folder...
xcopy "pages" "Vidyanti_Distribution\pages\" /E /I /Y

REM Create a simple README for distribution
echo 📝 Creating distribution README...
(
echo # Vidyanti - AI assisted tool for Teachers
echo.
echo ## Quick Start
echo.
echo 1. Double-click `Vidyanti_Installer.bat` to install
echo 2. Wait for installation to complete
echo 3. Double-click `Start_Vidyanti.bat` to run
echo 4. Create your account and start creating question papers!
echo.
echo ## Requirements
echo - Windows 10/11
echo - Python 3.8+ ^(will be installed if missing^)
echo - 2GB free disk space
echo.
echo ## Support
echo See README_WINDOWS.md for detailed instructions and troubleshooting.
echo.
echo ---
echo Vidyanti - Making question paper creation easier for teachers!
) > "Vidyanti_Distribution\README.txt"

REM Create version info
echo 📊 Creating version info...
(
echo Vidyanti Version: 1.0.0
echo Build Date: %date% %time%
echo Platform: Windows
echo.
echo Contents:
echo - Complete Vidyanti application
echo - Windows installer
echo - User documentation
echo - All required Python files
) > "Vidyanti_Distribution\VERSION.txt"

echo.
echo ================================================================
echo ✅ Distribution package created successfully!
echo ================================================================
echo.
echo Package location: Vidyanti_Distribution\
echo.
echo This folder contains everything needed to run Vidyanti on Windows:
echo   - Vidyanti_Installer.bat ^(one-click installer^)
echo   - Complete application files
echo   - Documentation
echo.
echo To distribute:
echo   1. Zip the Vidyanti_Distribution folder
echo   2. Share the ZIP file with users
echo   3. Users extract and run Vidyanti_Installer.bat
echo.
echo ================================================================
pause