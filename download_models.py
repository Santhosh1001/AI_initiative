"""
Model Download Script
Run this ONCE when you have internet connection to download required models
"""

import os
from sentence_transformers import SentenceTransformer, CrossEncoder

print("="*60)
print("Downloading Required Models for Offline Use")
print("="*60)
print("\nThis will download ~500MB of models.")
print("You only need to do this ONCE.\n")

# Create cache directory
cache_dir = os.path.join(os.getcwd(), '.cache')
os.makedirs(cache_dir, exist_ok=True)

try:
    # Download embedding model
    print("\n1. Downloading embedding model (all-MiniLM-L6-v2)...")
    print("   Size: ~90MB")
    embedding_model = SentenceTransformer(
        'all-MiniLM-L6-v2',
        cache_folder=cache_dir
    )
    print("   ✅ Embedding model downloaded successfully!")
    
    # Download re-ranker model
    print("\n2. Downloading re-ranker model (ms-marco-MiniLM-L-6-v2)...")
    print("   Size: ~90MB")
    reranker_model = CrossEncoder(
        'cross-encoder/ms-marco-MiniLM-L-6-v2',
        cache_dir=cache_dir
    )
    print("   ✅ Re-ranker model downloaded successfully!")
    
    print("\n" + "="*60)
    print("✅ All models downloaded successfully!")
    print("="*60)
    print("\nModels are cached in:", cache_dir)
    print("\nYou can now run the app OFFLINE!")
    print("Just run: python app.py")
    print("="*60)
    
except Exception as e:
    print(f"\n❌ Error downloading models: {e}")
    print("\nPlease check your internet connection and try again.")
    print("Or use a VPN if HuggingFace is blocked in your region.")
