@echo off
setlocal enabledelayedexpansion

echo.
echo ==========================================
echo   Enhanced Hackathon System Migration
echo ==========================================
echo.

REM Check if we're in the right directory
if not exist "app\main.py" (
    echo ERROR: Please run this script from the copilot directory
    echo Current directory should contain app\main.py
    pause
    exit /b 1
)

echo Current directory: %CD%
echo.

REM Get user input for new repository URL
set /p NEW_REPO_URL="Enter your new GitHub repository URL: "
if "%NEW_REPO_URL%"=="" (
    echo ERROR: Repository URL is required
    pause
    exit /b 1
)

echo.
echo Repository URL: %NEW_REPO_URL%
echo.

REM Create backup
set BACKUP_DIR=%CD%-backup-%date:~-4%-%date:~4,2%-%date:~7,2%
echo Creating backup at: %BACKUP_DIR%
xcopy /E /I /H /Y . "%BACKUP_DIR%" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Failed to create backup
    pause
    exit /b 1
)
echo ✓ Backup created successfully

REM Create clean copy
set CLEAN_DIR=%CD%-clean
echo Creating clean copy at: %CLEAN_DIR%
if exist "%CLEAN_DIR%" rmdir /S /Q "%CLEAN_DIR%"
xcopy /E /I /H /Y . "%CLEAN_DIR%" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Failed to create clean copy
    pause
    exit /b 1
)
echo ✓ Clean copy created successfully

REM Clean up unnecessary files in clean copy
echo Cleaning unnecessary files...
cd /d "%CLEAN_DIR%"

REM Remove git history
if exist ".git" rmdir /S /Q ".git" >nul 2>&1

REM Remove Python cache
for /d /r . %%d in (__pycache__) do if exist "%%d" rmdir /s /q "%%d" >nul 2>&1
del /s /q *.pyc >nul 2>&1
del /s /q *.pyo >nul 2>&1

REM Remove outputs and temp files
if exist "outputs" rmdir /S /Q "outputs" >nul 2>&1
del /q temp_* >nul 2>&1
del /q *.log >nul 2>&1

echo ✓ Cleanup completed

REM Create .gitignore
echo Creating .gitignore...
(
echo # Environment variables
echo .env
echo *.env
echo.
echo # Python
echo __pycache__/
echo *.py[cod]
echo *.so
echo .Python
echo venv/
echo env/
echo.
echo # IDE
echo .vscode/
echo .idea/
echo.
echo # OS
echo .DS_Store
echo Thumbs.db
echo.
echo # Generated outputs
echo outputs/
echo temp_*
echo *.log
echo.
echo # Backup directories
echo *backup*/
) > .gitignore
echo ✓ .gitignore created

REM Initialize git repository
echo Initializing git repository...
git init >nul 2>&1
if errorlevel 1 (
    echo ERROR: Git initialization failed
    echo Make sure Git is installed and in your PATH
    pause
    exit /b 1
)

git add . >nul 2>&1
git commit -m "Enhanced hackathon system with 100% JSON parsing reliability" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Git commit failed
    pause
    exit /b 1
)
echo ✓ Repository initialized and committed

REM Add remote and push
echo Adding remote repository...
git remote add origin %NEW_REPO_URL% >nul 2>&1
git branch -M main >nul 2>&1

echo Pushing to remote repository...
git push -u origin main
if errorlevel 1 (
    echo.
    echo ERROR: Push failed
    echo Please check:
    echo 1. Repository URL is correct
    echo 2. Repository exists and is empty
    echo 3. You have push permissions
    echo 4. GitHub authentication is set up
    echo.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo          MIGRATION COMPLETE!
echo ==========================================
echo.
echo ✓ Backup location: %BACKUP_DIR%
echo ✓ Clean repository: %CLEAN_DIR%
echo ✓ Remote repository: %NEW_REPO_URL%
echo.
echo Next steps:
echo 1. Visit your repository on GitHub
echo 2. Test the application with:
echo    python -m app.main --challenge "test app"
echo 3. Set up environment variables in new environment
echo.
echo Your enhanced hackathon system is now live!
echo.
pause