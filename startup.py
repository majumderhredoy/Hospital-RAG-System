# ============================================
# HOSPITAL RAG SYSTEM - Startup Script
# ============================================
# Run this ONCE before launching the app for
# the first time on any new computer or server.

import sys
import os

print("\n" + "="*60)
print("🏥 HOSPITAL RAG SYSTEM — STARTUP CHECKER")
print("="*60)


# ============================================
# STEP 1: Check Python version
# ============================================
print("\n📋 Checking Python version...")
version = sys.version_info
if version.major >= 3 and version.minor >= 8:
    print(f"  ✅ Python {version.major}.{version.minor} — OK!")
else:
    print(f"  ❌ Python {version.major}.{version.minor} too old! Need 3.8+")
    sys.exit(1)


# ============================================
# STEP 2: Check environment variables
# ============================================
print("\n📋 Checking environment variables...")
from dotenv import load_dotenv
load_dotenv()

from config import config
if config.validate():
    print("  ✅ All environment variables set!")
else:
    print("  ❌ Missing environment variables! Check your .env file.")
    sys.exit(1)


# ============================================
# STEP 3: Check documents exist
# ============================================
print("\n📋 Checking hospital documents...")
from src.utils import check_documents_exist, get_all_document_files

if check_documents_exist():
    files = get_all_document_files()
    print(f"  ✅ Found {len(files)} document(s)!")
    for f in files:
        print(f"     • {f}")
else:
    print("  ❌ No documents found!")
    print("  Please add hospital documents to the documents/ folder.")
    sys.exit(1)


# ============================================
# STEP 4: Check/Build vector store
# ============================================
print("\n📋 Checking knowledge base...")
from src.utils import check_vector_store_exists, rebuild_vector_store

if check_vector_store_exists():
    print("  ✅ Knowledge base already exists!")
else:
    print("  ⚠️  Knowledge base not found — building now...")
    print("  ⏳ This may take 1-2 minutes...")
    vs = rebuild_vector_store()
    if vs:
        print("  ✅ Knowledge base built successfully!")
    else:
        print("  ❌ Failed to build knowledge base!")
        sys.exit(1)


# ============================================
# STEP 5: Check logs folder
# ============================================
print("\n📋 Checking logs folder...")
from logger import setup_logs_folder
setup_logs_folder()
print("  ✅ Logs folder ready!")


# ============================================
# STEP 6: Run quick system test
# ============================================
print("\n📋 Running quick system test...")
from src.vector_database import load_vector_store, search_documents

try:
    vs = load_vector_store()
    results = search_documents("hospital doctor", vs, k=2)
    if results:
        print("  ✅ Search system working!")
    else:
        print("  ⚠️  Search returned no results — check your documents!")
except Exception as e:
    print(f"  ❌ Search system error: {e}")
    sys.exit(1)


# ============================================
# ALL DONE!
# ============================================
print("\n" + "="*60)
print("🎉 ALL CHECKS PASSED!")
print("="*60)
print("\n✅ Your Hospital RAG System is ready!")
print("\n🚀 To launch the app, run:")
print("   streamlit run app.py")
print("\n⚙️  To access admin panel:")
print("   Go to http://localhost:8501/admin")
print(f"   Password: {config.ADMIN_PASSWORD}")
print("\n📊 To view usage statistics:")
print("   python logger.py")
print("="*60 + "\n")