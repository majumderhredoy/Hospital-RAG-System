# ============================================
# HOSPITAL RAG SYSTEM - Document Loader
# ============================================
# This file reads all hospital documents and
# loads them into our system for AI processing.

import os
from pathlib import Path
from langchain_community.document_loaders import TextLoader, PyPDFLoader, Docx2txtLoader
from langchain_core.documents import Document


# The main folder where all hospital documents live
DOCUMENTS_PATH = Path("documents")


def load_txt_file(file_path: str) -> list[Document]:
    """Reads a .txt file and returns its content."""
    try:
        loader = TextLoader(file_path, encoding="utf-8")
        documents = loader.load()
        print(f"  ✅ Loaded TXT: {file_path}")
        return documents
    except Exception as e:
        print(f"  ❌ Error loading TXT {file_path}: {e}")
        return []


def load_pdf_file(file_path: str) -> list[Document]:
    """Reads a .pdf file and returns its content."""
    try:
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        print(f"  ✅ Loaded PDF: {file_path}")
        return documents
    except Exception as e:
        print(f"  ❌ Error loading PDF {file_path}: {e}")
        return []


def load_docx_file(file_path: str) -> list[Document]:
    """Reads a .docx (Word) file and returns its content."""
    try:
        loader = Docx2txtLoader(file_path)
        documents = loader.load()
        print(f"  ✅ Loaded DOCX: {file_path}")
        return documents
    except Exception as e:
        print(f"  ❌ Error loading DOCX {file_path}: {e}")
        return []


def load_all_documents() -> list[Document]:
    """
    Scans the entire documents/ folder and loads
    ALL files (.txt, .pdf, .docx) automatically.
    This is the main function we will call from other files.
    """
    all_documents = []

    print("\n📂 Scanning hospital documents folder...")
    print("=" * 50)

    # Check if documents folder exists
    if not DOCUMENTS_PATH.exists():
        print(f"❌ ERROR: '{DOCUMENTS_PATH}' folder not found!")
        print("Please create the documents folder and add hospital files.")
        return []

    # Walk through every subfolder and file
    for root, dirs, files in os.walk(DOCUMENTS_PATH):
        for file_name in files:
            file_path = os.path.join(root, file_name)
            file_extension = Path(file_name).suffix.lower()

            # Load based on file type
            if file_extension == ".txt":
                docs = load_txt_file(file_path)
                all_documents.extend(docs)

            elif file_extension == ".pdf":
                docs = load_pdf_file(file_path)
                all_documents.extend(docs)

            elif file_extension == ".docx":
                docs = load_docx_file(file_path)
                all_documents.extend(docs)

            else:
                print(f"  ⚠️  Skipping unsupported file: {file_name}")

    print("=" * 50)
    print(f"📊 Total documents loaded: {len(all_documents)}")
    print("✅ Document loading complete!\n")

    return all_documents


def test_document_loader():
    """
    Quick test function — run this to check if
    document loading is working correctly.
    """
    print("🧪 TESTING DOCUMENT LOADER")
    print("=" * 50)

    documents = load_all_documents()

    if documents:
        print(f"\n📄 Preview of first document:")
        print("-" * 40)
        # Show first 300 characters of first document
        print(documents[0].page_content[:300])
        print("-" * 40)
        print(f"Source: {documents[0].metadata}")
    else:
        print("❌ No documents found! Check your documents folder.")


# This runs ONLY when you run this file directly
# It will NOT run when imported from other files
if __name__ == "__main__":
    test_document_loader()