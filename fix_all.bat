@echo off
REM Complete Fix Script for Offline RAG Chatbot
REM Fixes: LangChain, Gradio compatibility, and Ollama integration

echo ========================================
echo Complete Installation Fix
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

echo Step 1: Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Step 2: Fixing LangChain packages...
pip uninstall langchain langchain-community langchain-core langchain-text-splitters langchain-ollama -y
pip install langchain langchain-community langchain-core langchain-text-splitters langchain-ollama

echo.
echo Step 3: Installing/Upgrading Gradio...
pip install gradio --upgrade

echo.
echo Step 4: Installing other dependencies...
pip install PyMuPDF sentence-transformers chromadb pyyaml numpy pandas tqdm transformers --upgrade

echo.
echo Step 5: Verifying installation...
python -c "import gradio; print('✅ Gradio version:', gradio.__version__)"
python -c "from langchain.text_splitter import RecursiveCharacterTextSplitter; print('✅ LangChain')"
python -c "from langchain_ollama import OllamaLLM; print('✅ LangChain Ollama')"
python -c "from sentence_transformers import SentenceTransformer; print('✅ Sentence Transformers')"
python -c "import chromadb; print('✅ ChromaDB')"

if %errorlevel% neq 0 (
    echo.
    echo ⚠️ Some packages may have issues
    echo Check the error messages above
) else (
    echo.
    echo ========================================
    echo ✅ All packages installed successfully!
    echo ========================================
)

echo.
echo Step 6: Testing modules...
python -c "from config_loader import get_config; get_config(); print('✅ Config loader works')"
python -c "from modules.ingestion import PDFParser; print('✅ Ingestion module works')"

echo.
echo ========================================
echo Fix Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Make sure Ollama is running: ollama serve
echo 2. Make sure you have a model: ollama list
echo 3. If no model, download: ollama pull llama3.2
echo 4. Run the app: python app.py
echo.
pause
