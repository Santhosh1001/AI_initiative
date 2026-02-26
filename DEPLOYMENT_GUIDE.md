# 📦 Deployment Guide

## Complete Step-by-Step Installation

### Phase 1: System Setup (5 minutes)

#### Windows
```cmd
1. Install Python 3.9+
   - Download: https://www.python.org/downloads/
   - ✅ IMPORTANT: Check "Add Python to PATH"

2. Install Ollama
   - Download: https://ollama.ai/download/windows
   - Run the installer

3. Verify installations:
   python --version
   ollama --version
```

#### Linux
```bash
# Install Python (usually pre-installed)
python3 --version

# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Verify
ollama --version
```

#### macOS
```bash
# Install Python using Homebrew
brew install python@3.11

# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Verify
python3 --version
ollama --version
```

### Phase 2: Project Setup (3 minutes)

#### Extract Project
```bash
# Extract the archive
tar -xzf OfflineRAGChatbot.tar.gz
cd OfflineRAGChatbot
```

#### Run Setup Script

**Windows:**
```cmd
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

The setup script will:
- ✅ Create virtual environment
- ✅ Install all dependencies
- ✅ Download embedding models
- ✅ Create directory structure

### Phase 3: Download AI Models (2 minutes)

```bash
# Recommended: Fast and accurate (3GB)
ollama pull llama3.2

# Alternative: More powerful (4.7GB)
ollama pull llama3.1

# Alternative: Lightweight (2GB)
ollama pull llama3.2:1b
```

### Phase 4: First Run (1 minute)

**Windows:**
```cmd
run.bat
```

**Linux/Mac:**
```bash
./run.sh
```

**Access the Interface:**
Open browser: http://127.0.0.1:7860

## Configuration Profiles

### Profile 1: Balanced (Default)
**Best for: General use, good speed and accuracy**

No changes needed - works out of the box!

### Profile 2: Maximum Speed
**Best for: Large document collections, when speed is critical**

Edit `config/config.yaml`:
```yaml
models:
  llm:
    model_name: "llama3.2:1b"  # Fastest model
  embeddings:
    model_name: "all-MiniLM-L6-v2"
    batch_size: 64

retrieval:
  search:
    top_k: 3
  reranking:
    enabled: false  # Disable for speed

ingestion:
  chunking:
    chunk_size: 256  # Smaller chunks for faster processing
```

**Expected Performance:**
- Document Processing: ~5 seconds per document
- Query Response: < 0.5 seconds

### Profile 3: Maximum Accuracy
**Best for: Critical applications, when accuracy is paramount**

Edit `config/config.yaml`:
```yaml
models:
  llm:
    model_name: "llama3.1:latest"  # Most powerful
    temperature: 0.05  # Very deterministic
  embeddings:
    model_name: "all-mpnet-base-v2"  # Best embeddings
    device: "cuda"  # Use GPU if available

retrieval:
  search:
    top_k: 10  # More candidates
    score_threshold: 0.8  # Higher threshold
  reranking:
    enabled: true
    top_n: 5  # Re-rank more results

ingestion:
  chunking:
    chunk_size: 768  # Larger chunks for context
    chunk_overlap: 256
```

**Expected Performance:**
- Document Processing: ~20 seconds per document
- Query Response: 1-2 seconds

### Profile 4: GPU Accelerated
**Best for: Users with NVIDIA GPUs**

1. Install CUDA support:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

2. Edit `config/config.yaml`:
```yaml
models:
  embeddings:
    device: "cuda"
    batch_size: 128  # Larger batches on GPU
```

**Expected Performance:**
- Document Processing: 3x faster
- Query Response: 2x faster

## Production Deployment

### Option 1: Local Desktop Application

**Best for: Personal use, small teams**

1. Follow standard installation
2. Keep Ollama running in background
3. Access via localhost:7860

**Pros:**
- ✅ Completely private
- ✅ No cloud costs
- ✅ Fast response times

### Option 2: Local Network Deployment

**Best for: Office environments, teams up to 50 users**

1. Deploy on a dedicated server/workstation
2. Edit `config/config.yaml`:
```yaml
ui:
  server_name: "0.0.0.0"  # Allow network access
  server_port: 7860
```

3. Access from other computers: `http://SERVER_IP:7860`

**Requirements:**
- Server with 16GB+ RAM
- Good CPU (8+ cores)
- Optional: GPU for faster inference

### Option 3: Docker Deployment

**Best for: Consistent deployments, easy scaling**

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Ollama
RUN curl -fsSL https://ollama.ai/install.sh | sh

# Set working directory
WORKDIR /app

# Copy application
COPY . .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Download models
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Expose port
EXPOSE 7860

# Start script
CMD ["python", "app.py"]
```

Build and run:
```bash
docker build -t rag-chatbot .
docker run -p 7860:7860 -v $(pwd)/User_Data:/app/User_Data rag-chatbot
```

## Performance Optimization

### CPU Optimization

1. **Use Process Affinity:**
```bash
# Linux: Pin to specific cores
taskset -c 0-7 python app.py
```

2. **Increase Thread Count:**
Edit `config/config.yaml`:
```yaml
performance:
  parallel:
    enabled: true
    max_workers: 8  # Match your CPU cores
```

### Memory Optimization

1. **For Low RAM (8GB):**
```yaml
models:
  embeddings:
    batch_size: 16  # Smaller batches
    
retrieval:
  search:
    top_k: 3  # Fewer results
```

2. **For High RAM (32GB+):**
```yaml
models:
  embeddings:
    batch_size: 128
    
performance:
  cache:
    enabled: true
    max_size: 5000  # Cache more responses
```

### Storage Optimization

1. **SSD Storage:**
   - Place `User_Data/chroma_db/` on SSD
   - Significantly faster vector search

2. **Database Optimization:**
```bash
# Vacuum SQLite databases monthly
sqlite3 User_Data/database/documents.db "VACUUM;"
sqlite3 User_Data/database/feedback.db "VACUUM;"
```

## Maintenance

### Daily Tasks
- ✅ Check application logs: `User_Data/logs/chatbot.log`
- ✅ Monitor disk space in `User_Data/`

### Weekly Tasks
- ✅ Review feedback statistics
- ✅ Clear old cache files if needed

### Monthly Tasks
- ✅ Update Ollama models: `ollama pull llama3.2`
- ✅ Update Python packages: `pip install --upgrade -r requirements.txt`
- ✅ Vacuum databases (see above)
- ✅ Review and archive old logs

## Monitoring

### Health Check Script

Create `health_check.py`:
```python
import requests
import sys

def check_health():
    try:
        # Check Ollama
        response = requests.get("http://localhost:11434/api/tags")
        if response.status_code != 200:
            print("❌ Ollama not responding")
            return False
        
        # Check Gradio app
        response = requests.get("http://localhost:7860")
        if response.status_code != 200:
            print("❌ Application not responding")
            return False
        
        print("✅ All systems operational")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    sys.exit(0 if check_health() else 1)
```

Run periodically:
```bash
python health_check.py
```

### Log Monitoring

Monitor for errors:
```bash
# Watch logs in real-time
tail -f User_Data/logs/chatbot.log

# Check for errors
grep ERROR User_Data/logs/chatbot.log
```

## Backup Strategy

### Critical Data to Backup

1. **Vector Database:** `User_Data/chroma_db/`
2. **SQLite Databases:** `User_Data/database/*.db`
3. **Uploaded Documents:** `User_Data/uploads/`
4. **Configuration:** `config/config.yaml`

### Backup Script

**Windows (backup.bat):**
```cmd
@echo off
set BACKUP_DIR=backups\%date:~-4,4%%date:~-7,2%%date:~-10,2%
mkdir %BACKUP_DIR%
xcopy User_Data %BACKUP_DIR%\User_Data /E /I /Y
echo Backup completed: %BACKUP_DIR%
```

**Linux/Mac (backup.sh):**
```bash
#!/bin/bash
BACKUP_DIR="backups/$(date +%Y%m%d)"
mkdir -p "$BACKUP_DIR"
cp -r User_Data "$BACKUP_DIR/"
echo "Backup completed: $BACKUP_DIR"
```

## Troubleshooting

### Issue: High Memory Usage

**Solution:**
```yaml
# Reduce batch sizes
models:
  embeddings:
    batch_size: 8  # From 32
```

### Issue: Slow Queries

**Solutions:**
1. Check number of documents
2. Reduce `top_k` to 3
3. Disable re-ranking temporarily
4. Consider GPU acceleration

### Issue: Ollama Connection Failed

**Solutions:**
1. Ensure Ollama is running: `ollama serve`
2. Check port 11434 is not blocked
3. Restart Ollama service

### Issue: Out of Disk Space

**Solutions:**
1. Clear old logs: `rm User_Data/logs/*.log.1`
2. Remove old exports: `rm User_Data/exports/*`
3. Optimize databases: `VACUUM`

## Security Considerations

### For Production Deployment

1. **Enable Authentication:**
   - Use reverse proxy (nginx) with basic auth
   - Or implement user authentication in Gradio

2. **Firewall Rules:**
```bash
# Only allow specific IPs
sudo ufw allow from 192.168.1.0/24 to any port 7860
```

3. **HTTPS:**
   - Use nginx reverse proxy with SSL
   - Or use ngrok for temporary secure access

4. **Data Isolation:**
   - Use separate `User_Data` directories per user
   - Implement user-based vector store collections

## Support & Resources

- 📖 Full Documentation: `README.md`
- 🚀 Quick Start: `QUICKSTART.md`
- 📝 Configuration: `config/config.yaml`
- 📊 Logs: `User_Data/logs/chatbot.log`

**For issues:**
1. Check logs first
2. Review troubleshooting section
3. Consult documentation
4. Check GitHub issues

---

**Happy Deploying! 🚀**
