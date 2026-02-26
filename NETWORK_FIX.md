# 🌐 Network Timeout Fix - Complete Guide

## 🎯 The Problem

You're getting:
```
httpx.ConnectTimeout: timed out
```

**Cause:** The app is trying to download AI models from HuggingFace but:
1. Your internet connection is slow/unstable
2. HuggingFace is blocked/slow in your region
3. Corporate firewall is blocking it
4. Models aren't cached locally yet

## ✅ SOLUTION - 3 Options

### Option 1: Download Models When Internet Works (BEST)

**When you have stable internet:**

```powershell
# Run the download script
python download_models.py
```

This downloads ~500MB of models **ONCE**. After that, the app works offline forever!

---

### Option 2: Use VPN/Proxy (If HuggingFace is Blocked)

**If HuggingFace is blocked in your region:**

1. **Connect to VPN**
2. **Run download script:**
   ```powershell
   python download_models.py
   ```
3. **Disconnect VPN**
4. **Run app (now works offline):**
   ```powershell
   python app.py
   ```

---

### Option 3: Manual Model Download

**Download models manually from another computer:**

#### Step 1: Download on Computer with Internet

Go to these URLs and download all files:

**Embedding Model:**
https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/main

Download these files:
- `config.json`
- `pytorch_model.bin` or `model.safetensors`
- `tokenizer_config.json`
- `vocab.txt`
- `special_tokens_map.json`
- All files in `1_Pooling/` folder

**Re-ranker Model:**
https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2/tree/main

Download these files:
- `config.json`
- `pytorch_model.bin` or `model.safetensors`
- `tokenizer_config.json`
- `vocab.txt`
- `special_tokens_map.json`

#### Step 2: Copy to Your Computer

Create this folder structure:
```
C:\Users\sesa714229\PycharmProjects\Local_AI_Engine\.cache\
└── huggingface\
    └── hub\
        ├── models--sentence-transformers--all-MiniLM-L6-v2\
        │   └── snapshots\
        │       └── <hash>\
        │           └── (all downloaded files)
        └── models--cross-encoder--ms-marco-MiniLM-L6-v2\
            └── snapshots\
                └── <hash>\
                    └── (all downloaded files)
```

#### Step 3: Run App
```powershell
python app.py
```

---

## 🚀 Quick Fix (For Now)

**If you need the app working NOW and can wait:**

### Solution A: Increase Timeout

Create this file: `fix_timeout.py`

```python
import os

# Increase timeout to 10 minutes
os.environ['HF_HUB_DOWNLOAD_TIMEOUT'] = '600'

# Now run the app
exec(open('app.py').read())
```

Run it:
```powershell
python fix_timeout.py
```

This gives HuggingFace more time to respond.

### Solution B: Use Mobile Hotspot

If corporate network is blocking:

1. **Connect to mobile hotspot**
2. **Run:**
   ```powershell
   python download_models.py
   ```
3. **Switch back to regular network**
4. **Run app (works offline now)**

---

## 📊 Understanding the Error

### What Happened:

```
2026-02-04 22:10:02 - Started downloading
2026-02-04 22:16:08 - Timeout (6 minutes!)
2026-02-04 22:17:33 - Retry 1 failed
2026-02-04 22:18:59 - Retry 2 failed
2026-02-04 22:20:27 - Retry 3 failed
2026-02-04 22:21:59 - Retry 4 failed
2026-02-04 22:23:32 - Retry 5 failed - GAVE UP
```

The app tried for **13 minutes** to download but couldn't connect!

### Why It Happened:

1. ❌ Slow/unstable internet
2. ❌ HuggingFace servers overloaded
3. ❌ Corporate firewall blocking
4. ❌ Region restrictions

---

## ✅ Recommended Steps (In Order)

### Step 1: Check Internet

```powershell
# Test if you can reach HuggingFace
ping huggingface.co

# Test download speed
curl https://huggingface.co
```

If these fail → Internet/firewall issue

### Step 2: Download Models

**Best time:** Off-peak hours (early morning, late night)

```powershell
python download_models.py
```

**Expected time:**
- Good connection: 2-5 minutes
- Slow connection: 10-20 minutes
- Very slow: 30-60 minutes

### Step 3: Verify Download

```powershell
# Check if models are cached
python -c "import os; print('✅ Cache exists' if os.path.exists('.cache') else '❌ No cache')"
```

### Step 4: Run App

```powershell
python app.py
```

Should start in **10-20 seconds** (no more timeouts!)

---

## 🔧 Alternative: Use Different Models

If you absolutely cannot download, use smaller models:

Edit `config/config.yaml`:

```yaml
models:
  embeddings:
    model_name: "paraphrase-MiniLM-L3-v2"  # Smaller, faster
```

These might already be cached or download faster.

---

## 💡 Pro Tips

### For Slow Internet:

```powershell
# Download one model at a time
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2', cache_folder='./.cache')"

# Then download re-ranker
python -c "from sentence_transformers import CrossEncoder; CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')"
```

### For Corporate Network:

1. Request IT to whitelist: `huggingface.co`
2. OR download at home, copy `.cache` folder to work computer
3. OR use mobile hotspot temporarily

### For Blocked Regions:

1. Use VPN (ProtonVPN, NordVPN, etc.)
2. Download models
3. Disconnect VPN
4. App works offline

---

## 🆘 Troubleshooting

### "Still timing out!"

**Solutions:**
1. Try at different time of day
2. Use mobile hotspot
3. Use VPN
4. Download manually (Option 3 above)

### "Download script fails"

```powershell
# Try with pip instead
pip download sentence-transformers

# Or use huggingface-cli
pip install huggingface_hub
huggingface-cli download sentence-transformers/all-MiniLM-L6-v2
```

### "Cache folder not found"

```powershell
# Create it manually
mkdir .cache
mkdir .cache\huggingface
mkdir .cache\huggingface\hub
```

---

## 📋 Complete Solution Steps

```powershell
# 1. Navigate to project
cd C:\Users\sesa714229\PycharmProjects\Local_AI_Engine

# 2. Download models (WHEN YOU HAVE INTERNET)
python download_models.py

# Wait for completion (2-30 minutes depending on internet)

# 3. Verify download
dir .cache

# Should see folders with model files

# 4. Run app (now works offline)
python app.py

# 5. Success! No more timeouts!
```

---

## ✅ Success Indicators

### Models Downloaded Successfully:

```
✅ All models downloaded successfully!
Models are cached in: .cache
You can now run the app OFFLINE!
```

### App Starts Without Timeout:

```
2026-02-04 15:28:09,700 - INFO - Loading embedding model: all-MiniLM-L6-v2
2026-02-04 15:28:10,966 - INFO - Embedding dimension: 384  ← Fast!
2026-02-04 15:28:11,072 - INFO - Vector store initialized
* Running on local URL:  http://127.0.0.1:7860
```

Total time: **10-20 seconds** (not 13 minutes!)

---

## 🎯 Summary

**Problem:** Network timeout downloading models  
**Cause:** Slow/blocked internet connection  
**Solution:** Download models once when internet works  
**Time:** 5-30 minutes (one time only)  
**Result:** App works completely offline forever

**Next Steps:**
1. Wait for stable internet
2. Run `python download_models.py`
3. Models cache locally
4. App works offline from then on

---

**The app is designed to work OFFLINE - you just need to download models ONCE!** 🚀
