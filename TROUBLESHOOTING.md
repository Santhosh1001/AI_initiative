# 🔧 Installation Troubleshooting Guide

## Error: "No module named 'langchain_core.text_splitter'"

This is the error you encountered. Here are the solutions:

### Solution 1: Install Correct LangChain Packages (Recommended)

```bash
# Activate virtual environment first
# Windows:
.venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate

# Install/upgrade all langchain packages
pip install langchain langchain-community langchain-core langchain-text-splitters --upgrade
```

### Solution 2: Install All Dependencies Fresh

```bash
# Remove old installations
pip uninstall langchain langchain-community langchain-core -y

# Install fresh
pip install -r requirements.txt --upgrade
```

### Solution 3: Use the Fixed Code

I've updated the code to handle missing dependencies gracefully. Just update your files:

**File: `modules/ingestion/chunker.py`** - Now includes fallback text splitter

---

## Common Installation Errors & Solutions

### Error: "pip is not recognized"

**Cause:** pip not in PATH or virtual environment not activated

**Solution:**
```bash
# Windows - Activate venv:
.venv\Scripts\activate

# Linux/Mac - Activate venv:
source venv/bin/activate

# Verify pip:
python -m pip --version
```

### Error: "Microsoft Visual C++ 14.0 is required" (Windows)

**Cause:** Some packages need C++ build tools

**Solution:**
```bash
# Option 1: Install Visual C++ Build Tools
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Option 2: Use pre-built wheels
pip install --only-binary :all: chromadb sentence-transformers
```

### Error: "Could not build wheels for hnswlib"

**Cause:** Missing compiler for chromadb dependency

**Solution:**
```bash
# Windows:
# Install Visual Studio Build Tools (see above)

# Linux:
sudo apt-get install build-essential python3-dev

# Mac:
xcode-select --install

# Then retry:
pip install chromadb
```

### Error: "No matching distribution found for torch"

**Cause:** PyTorch version mismatch or platform issue

**Solution:**
```bash
# For CPU only (most users):
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# For NVIDIA GPU:
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# Note: torch is optional, sentence-transformers will install it
```

### Error: "ImportError: DLL load failed" (Windows)

**Cause:** Missing Visual C++ Redistributables

**Solution:**
```bash
# Download and install:
# https://aka.ms/vs/17/release/vc_redist.x64.exe

# Then reinstall packages:
pip install --force-reinstall chromadb sentence-transformers
```

### Error: "chromadb.errors.ChromaError: Could not connect"

**Cause:** ChromaDB initialization issue

**Solution:**
```bash
# Reinstall chromadb
pip uninstall chromadb -y
pip install chromadb --upgrade

# Clear chromadb cache
rm -rf User_Data/chroma_db/*  # Linux/Mac
# or
rmdir /s /q User_Data\chroma_db  # Windows
```

### Error: "ModuleNotFoundError: No module named 'fitz'"

**Cause:** PyMuPDF not installed correctly

**Solution:**
```bash
pip install PyMuPDF --upgrade
# Note: imports as 'fitz', installed as 'PyMuPDF'
```

### Error: "sentence_transformers requires transformers"

**Cause:** Missing transformers dependency

**Solution:**
```bash
pip install transformers sentence-transformers --upgrade
```

---

## Step-by-Step Fresh Installation

If you have multiple errors, start fresh:

### Windows

```cmd
REM 1. Delete old virtual environment
rmdir /s /q .venv

REM 2. Create new virtual environment
python -m venv .venv

REM 3. Activate
.venv\Scripts\activate

REM 4. Upgrade pip
python -m pip install --upgrade pip setuptools wheel

REM 5. Install dependencies
pip install -r requirements.txt

REM 6. Verify installation
python -c "import gradio; import chromadb; from sentence_transformers import SentenceTransformer; print('✅ All packages installed')"
```

### Linux/Mac

```bash
# 1. Delete old virtual environment
rm -rf venv

# 2. Create new virtual environment
python3 -m venv venv

# 3. Activate
source venv/bin/activate

# 4. Upgrade pip
pip install --upgrade pip setuptools wheel

# 5. Install dependencies
pip install -r requirements.txt

# 6. Verify installation
python -c "import gradio; import chromadb; from sentence_transformers import SentenceTransformer; print('✅ All packages installed')"
```

---

## Manual Package Installation (If requirements.txt fails)

Install packages one by one to identify issues:

```bash
# 1. Core packages
pip install pyyaml
pip install gradio

# 2. Document processing
pip install PyMuPDF

# 3. AI/ML packages
pip install numpy pandas
pip install sentence-transformers
pip install transformers

# 4. LangChain
pip install langchain
pip install langchain-community
pip install langchain-core
pip install langchain-text-splitters

# 5. Vector database
pip install chromadb

# 6. Utilities
pip install tqdm
```

---

## Verification Commands

After installation, verify everything works:

```bash
# Test imports
python -c "import yaml; print('✅ PyYAML')"
python -c "import gradio; print('✅ Gradio')"
python -c "import fitz; print('✅ PyMuPDF')"
python -c "from sentence_transformers import SentenceTransformer; print('✅ Sentence Transformers')"
python -c "import chromadb; print('✅ ChromaDB')"
python -c "from langchain.text_splitter import RecursiveCharacterTextSplitter; print('✅ LangChain')"
python -c "from transformers import AutoModel; print('✅ Transformers')"

# Test config loader
python -c "from config_loader import get_config; c = get_config(); print('✅ Config Loader')"

# Test modules
python -c "from modules.ingestion import PDFParser, Chunker, Embedder; print('✅ Ingestion')"
python -c "from modules.storage import VectorStore; print('✅ Storage')"
python -c "from modules.retrieval import Retriever; print('✅ Retrieval')"
python -c "from modules.generation import QueryHandler; print('✅ Generation')"
```

---

## Quick Fix Script

Create and run this script to fix your installation:

**fix_installation.bat** (Windows):
```cmd
@echo off
echo Fixing installation...

.venv\Scripts\activate

echo Uninstalling old langchain packages...
pip uninstall langchain langchain-community langchain-core langchain-text-splitters -y

echo Installing fresh packages...
pip install langchain langchain-community langchain-core langchain-text-splitters --upgrade

echo Installing other dependencies...
pip install -r requirements.txt --upgrade

echo Testing installation...
python -c "from langchain.text_splitter import RecursiveCharacterTextSplitter; print('✅ LangChain fixed!')"

echo Done!
pause
```

**fix_installation.sh** (Linux/Mac):
```bash
#!/bin/bash

echo "Fixing installation..."

source venv/bin/activate

echo "Uninstalling old langchain packages..."
pip uninstall langchain langchain-community langchain-core langchain-text-splitters -y

echo "Installing fresh packages..."
pip install langchain langchain-community langchain-core langchain-text-splitters --upgrade

echo "Installing other dependencies..."
pip install -r requirements.txt --upgrade

echo "Testing installation..."
python -c "from langchain.text_splitter import RecursiveCharacterTextSplitter; print('✅ LangChain fixed!')"

echo "Done!"
```

---

## Alternative: Minimal Installation

If you keep having issues, use minimal installation:

```bash
# Install only essential packages
pip install gradio PyMuPDF pyyaml numpy pandas sentence-transformers chromadb

# The code now has fallbacks for missing packages
```

---

## Python Version Issues

### Error: "Python 3.9 or higher required"

**Solution:**
```bash
# Check your Python version
python --version

# If < 3.9, install Python 3.11 from:
# https://www.python.org/downloads/
```

### Error: "asyncio issues" or "event loop errors"

**Cause:** Python version compatibility

**Solution:**
```bash
# Use Python 3.11 (most stable)
python3.11 -m venv venv
```

---

## Getting Help

If none of these solutions work:

1. **Check the logs:**
   ```bash
   # Look for detailed error messages
   python app.py 2>&1 | tee error.log
   ```

2. **Share the full error:**
   - Copy the entire traceback
   - Note your Python version: `python --version`
   - Note your OS: Windows/Linux/Mac

3. **Try the demo:**
   ```bash
   # This works without most dependencies
   python demo.py
   ```

---

## Success Checklist

- [ ] Virtual environment activated (shows `.venv` or `venv` in prompt)
- [ ] pip upgraded: `pip --version` shows 23.0+
- [ ] Python 3.9+: `python --version`
- [ ] All packages installed: Run verification commands above
- [ ] Config loads: `python -c "from config_loader import get_config; get_config()"`
- [ ] Modules import: Run import tests above
- [ ] Ollama installed and running: `ollama list`

If all checked, you're ready to run:
```bash
python app.py
```

🎉 Good luck!
