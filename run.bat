@echo off
echo ====================================
echo Starting Offline RAG Chatbot...
echo ====================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if Ollama is running
echo Checking Ollama connection...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Cannot connect to Ollama
    echo Please ensure Ollama is running:
    echo   1. Open a new terminal
    echo   2. Run: ollama serve
    echo.
    echo Attempting to continue anyway...
    echo.
)

REM Start the application
echo Starting application...
echo.
python app.py

pause
