@echo off
title GitHub Repository Publisher
cd /d "%~dp0"

echo ===================================================
echo     J.A.R.V.I.S. GITHUB REPOSITORY PUBLISHER
echo ===================================================
echo.

echo Checking GitHub authentication...
gh auth status >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [!] You need to log into GitHub first.
    echo Please follow the prompts on screen to log in via browser.
    echo.
    gh auth login --web -h github.com
)

echo.
echo [1/2] Creating new repository on your GitHub account...
gh repo create jarvis-ai --public --source=. --remote=origin

echo.
echo [2/2] Pushing files to main branch...
git push -u origin main

echo.
echo ===================================================
echo   SUCCESS! Your repository is live on GitHub!
echo ===================================================
pause
