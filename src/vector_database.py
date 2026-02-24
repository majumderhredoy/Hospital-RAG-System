# ============================================
# HOSPITAL RAG SYSTEM - Embeddings & Vector DB
# ============================================

import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

load_dotenv()

VECTOR_STORE_PATH = "vector_store"


def get_embeddings_model():
    """
    Uses a FREE local embedding model from HuggingFace.
    No API key needed! Runs on your computer directly.
    """
    print("⏳ Loading embedding model (first time may take 1-2 mins to download)...")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )

    print("✅ Embedding model loaded successfully!")
    return embeddings


def create_vector_store(chunks: list) -> FAISS:
    print("\n🔢 Converting chunks to embeddings...")
    print("⏳ Please wait...")
    print("=" * 50)

    embeddings = get_embeddings_model()

    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings
    )

    vector_store.save_local(VECTOR_STORE_PATH)
    print(f"✅ Vector store created with {len(chunks)} chunks!")
    print(f"💾 Saved to: {VECTOR_STORE_PATH}/")
    print("=" * 50)

    return vector_store


def load_vector_store() -> FAISS:
    if not Path(VECTOR_STORE_PATH).exists():
        raise FileNotFoundError(
            "❌ Vector store not found! "
            "Please run create_vector_store() first."
        )

    embeddings = get_embeddings_model()

    vector_store = FAISS.load_local(
        VECTOR_STORE_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )

    print("✅ Vector store loaded from disk!")
    return vector_store


def search_documents(query: str, vector_store: FAISS, k: int = 4) -> list:
    results = vector_store.similarity_search(query, k=k)
    return results


def test_vector_database():
    from src.document_loader import load_all_documents
    from src.embeddings import split_documents

    print("🧪 TESTING VECTOR DATABASE")
    print("=" * 50)

    documents = load_all_documents()
    chunks = split_documents(documents)
    vector_store = create_vector_store(chunks)

    print("\n🔍 Testing search query...")
    print("-" * 40)
    test_query = "Is there a cardiologist in the hospital?"
    print(f"Query: '{test_query}'")
    print("-" * 40)

    results = search_documents(test_query, vector_store)

    print(f"\n📋 Top {len(results)} relevant chunks found:\n")
    for i, result in enumerate(results):
        print(f"Result {i+1}:")
        print(result.page_content[:300])
        print("-" * 40)

    print("\n✅ Vector database test complete!")


if __name__ == "__main__":
    test_vector_database()