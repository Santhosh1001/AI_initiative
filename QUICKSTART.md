# 🚀 Quick Start Guide

## For Absolute Beginners

### Windows Users

1. **Download and Install Prerequisites**
   - Install Python 3.9+: https://www.python.org/downloads/
     - ✅ Check "Add Python to PATH" during installation
   - Install Ollama: https://ollama.ai/download/windows

2. **Setup the Chatbot**
   ```cmd
   # Double-click setup.bat
   # OR run in terminal:
   setup.bat
   ```

3. **Download AI Model**
   ```cmd
   ollama pull llama3.2
   ```

4. **Run the Chatbot**
   ```cmd
   # Double-click run.bat
   # OR run in terminal:
   run.bat
   ```

5. **Access the Interface**
   - Open browser: http://127.0.0.1:7860

### Linux/Mac Users

1. **Install Prerequisites**
   ```bash
   # Install Ollama
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # Python 3.9+ should be pre-installed
   # Check with: python3 --version
   ```

2. **Setup the Chatbot**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. **Download AI Model**
   ```bash
   ollama pull llama3.2
   ```

4. **Run the Chatbot**
   ```bash
   chmod +x run.sh
   ./run.sh
   ```

5. **Access the Interface**
   - Open browser: http://127.0.0.1:7860

## First-Time Usage

### Step 1: Upload a Document

1. Click **"📤 Upload Documents"** tab
2. Click **"Select PDF File"**
3. Choose your PDF document
4. Click **"Process Document"**
5. Wait for "✅ Successfully processed" message

### Step 2: Ask Questions

1. Click **"💬 Chat"** tab
2. Type your question:
   ```
   Example: "What is the main topic of this document?"
   Example: "Summarize the key findings"
   Example: "What does page 5 say about climate change?"
   ```
3. Press Enter or click **"Send"**
4. Get your answer with source citations!

## Common Questions

### Q: How do I know if it's working?

A: After uploading a document, you should see:
```
✅ Successfully processed 'your_document.pdf'
- Pages: 10
- Chunks: 25
```

### Q: Why is it slow the first time?

A: The first query downloads and caches the AI models. Subsequent queries will be much faster (< 1 second).

### Q: Can I upload multiple documents?

A: Yes! Upload as many PDFs as you want. The chatbot will search across all of them.

### Q: How accurate is it?

A: The chatbot only answers based on your uploaded documents. If the information isn't in the documents, it will tell you.

### Q: Is my data private?

A: Yes! Everything runs locally on your computer. No data is sent to the cloud.

### Q: What file formats are supported?

A: Currently only PDF files. Make sure the PDF has selectable text (not scanned images).

## Tips for Best Results

1. **Upload Quality PDFs**: Text-based PDFs work best (not scanned images)
2. **Ask Specific Questions**: Instead of "Tell me about X", ask "What are the key benefits of X?"
3. **Use Multiple Documents**: Upload related documents for comprehensive answers
4. **Check Sources**: The chatbot shows which page each answer comes from
5. **Provide Feedback**: Use the feedback buttons to help improve responses

## Troubleshooting

### Problem: "Cannot connect to Ollama"

**Solution**:
```bash
# Open a separate terminal
ollama serve

# Then run the chatbot again
```

### Problem: "No documents uploaded yet"

**Solution**: Upload at least one PDF document first

### Problem: "I don't have enough information"

**Solution**: The answer isn't in your uploaded documents. Try:
- Uploading more relevant documents
- Rephrasing your question
- Checking if the information is actually in the PDF

### Problem: Slow responses

**Solution**: 
- First query is slow (downloads models)
- Subsequent queries should be < 1 second
- If still slow, try:
  ```yaml
  # Edit config/config.yaml
  retrieval:
    search:
      top_k: 3  # Reduce from 5
  ```

## Advanced Usage

### Configure for Maximum Speed

Edit `config/config.yaml`:
```yaml
retrieval:
  search:
    top_k: 3
    
models:
  embeddings:
    model_name: "all-MiniLM-L6-v2"
    batch_size: 32
```

### Configure for Maximum Accuracy

Edit `config/config.yaml`:
```yaml
retrieval:
  search:
    top_k: 7
    score_threshold: 0.75
  reranking:
    enabled: true
    
models:
  embeddings:
    model_name: "all-mpnet-base-v2"
```

### Use a More Powerful AI Model

```bash
# Download Llama 3.1 (8B parameters, more powerful)
ollama pull llama3.1

# Edit config/config.yaml
models:
  llm:
    model_name: "llama3.1:latest"
```

## Getting Help

1. **Check Logs**: Look in `User_Data/logs/chatbot.log`
2. **Read README**: Full documentation in `README.md`
3. **Check Configuration**: Review `config/config.yaml`
4. **Test Connection**: 
   ```bash
   curl http://localhost:11434/api/tags
   ```

## Next Steps

- 📖 Read the full README.md for detailed documentation
- ⚙️ Customize config/config.yaml for your needs
- 📊 Check the Statistics tab to monitor performance
- 🎯 Experiment with different question styles

**Enjoy your personal AI document assistant!** 🎉
