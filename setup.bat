@echo off
echo ====================================
echo Offline RAG Chatbot - Setup Script
echo ====================================
echo.

REM Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9 or higher from python.org
    pause
    exit /b 1
)

echo Step 1: Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

echo.
echo Step 2: Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Step 3: Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Step 4: Installing requirements...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install requirements
    pause
    exit /b 1
)

echo.
echo Step 5: Creating directory structure...
if not exist "User_Data" mkdir User_Data
if not exist "User_Data\chroma_db" mkdir User_Data\chroma_db
if not exist "User_Data\uploads" mkdir User_Data\uploads
if not exist "User_Data\database" mkdir User_Data\database
if not exist "User_Data\exports" mkdir User_Data\exports
if not exist "User_Data\logs" mkdir User_Data\logs
if not exist "User_Data\qa_data" mkdir User_Data\qa_data
if not exist "User_Data\cache" mkdir User_Data\cache

echo.
echo Step 6: Downloading embedding models...
python -c "from sentence_transformers import SentenceTransformer; print('Downloading embedding model...'); SentenceTransformer('all-MiniLM-L6-v2'); print('Model downloaded successfully!')"

echo.
echo ====================================
echo Setup completed successfully!
echo ====================================
echo.
echo Next steps:
echo 1. Install Ollama from: https://ollama.ai/download/windows
echo 2. Run: ollama pull llama3.2
echo 3. Run: run.bat to start the chatbot
echo.
pause
