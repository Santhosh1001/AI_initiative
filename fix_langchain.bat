@echo off
REM Quick Fix Script for "No module named 'langchain_core.text_splitter'" error
REM Run this in your project directory with virtual environment

echo ========================================
echo LangChain Installation Fix
echo ========================================
echo.

REM Check if virtual environment is activated
if not defined VIRTUAL_ENV (
    echo Activating virtual environment...
    if exist .venv\Scripts\activate.bat (
        call .venv\Scripts\activate.bat
    ) else if exist venv\Scripts\activate.bat (
        call venv\Scripts\activate.bat
    ) else (
        echo ERROR: Virtual environment not found!
        echo Please run setup.bat first
        pause
        exit /b 1
    )
)

echo.
echo Step 1: Removing old LangChain packages...
pip uninstall langchain langchain-community langchain-core langchain-text-splitters -y

echo.
echo Step 2: Installing LangChain packages...
pip install langchain langchain-community langchain-core langchain-text-splitters

echo.
echo Step 3: Verifying installation...
python -c "from langchain.text_splitter import RecursiveCharacterTextSplitter; print('✅ LangChain installed correctly!')"

if %errorlevel% neq 0 (
    echo.
    echo ❌ Installation verification failed!
    echo Trying alternative installation...
    pip install langchain==0.1.0 langchain-community==0.0.20 langchain-core==0.1.23 langchain-text-splitters==0.0.1
    python -c "from langchain.text_splitter import RecursiveCharacterTextSplitter; print('✅ LangChain installed correctly!')"
)

echo.
echo Step 4: Installing other dependencies...
pip install PyMuPDF sentence-transformers chromadb gradio pyyaml numpy pandas tqdm transformers --upgrade

echo.
echo ========================================
echo Fix Complete!
echo ========================================
echo.
echo You can now run: python app.py
echo.
pause
