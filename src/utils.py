# ============================================
# HOSPITAL RAG SYSTEM - Utility Functions
# ============================================
# Helper functions used across the whole project

import os
import shutil
from pathlib import Path
from datetime import datetime


# ============================================
# PATHS
# ============================================
DOCUMENTS_PATH = Path("documents")
VECTOR_STORE_PATH = Path("vector_store")


def check_documents_exist() -> bool:
    """
    Checks if there are any documents in the
    documents folder. Returns True or False.
    """
    if not DOCUMENTS_PATH.exists():
        return False

    for root, dirs, files in os.walk(DOCUMENTS_PATH):
        for file in files:
            if file.endswith((".txt", ".pdf", ".docx")):
                return True
    return False


def check_vector_store_exists() -> bool:
    """
    Checks if the vector store (AI database)
    already exists on disk.
    """
    index_file = VECTOR_STORE_PATH / "index.faiss"
    return index_file.exists()


def delete_vector_store():
    """
    Deletes the existing vector store so it
    can be rebuilt with new/updated documents.
    Used when management adds new hospital info.
    """
    if VECTOR_STORE_PATH.exists():
        shutil.rmtree(VECTOR_STORE_PATH)
        VECTOR_STORE_PATH.mkdir()
        print("🗑️  Old vector store deleted successfully!")
    else:
        print("⚠️  No vector store found to delete.")


def get_all_document_files() -> list:
    """
    Returns a list of all document files
    found in the documents folder.
    """
    files = []
    if not DOCUMENTS_PATH.exists():
        return files

    for root, dirs, doc_files in os.walk(DOCUMENTS_PATH):
        for file in doc_files:
            if file.endswith((".txt", ".pdf", ".docx")):
                files.append(os.path.join(root, file))
    return files


def get_system_status() -> dict:
    """
    Returns the current status of the whole system.
    Useful for the admin panel later.
    """
    doc_files = get_all_document_files()

    status = {
        "documents_found": len(doc_files),
        "document_files": doc_files,
        "vector_store_ready": check_vector_store_exists(),
        "documents_path": str(DOCUMENTS_PATH),
        "vector_store_path": str(VECTOR_STORE_PATH),
        "last_checked": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    return status


def format_answer_for_display(result: dict) -> str:
    """
    Takes a RAG result and formats it nicely
    for display in the chat interface.
    """
    answer = result.get("answer", "No answer found.")
    sources = result.get("sources", [])

    formatted = f"{answer}"

    if sources:
        formatted += "\n\n---"
        formatted += "\n📄 *Information sourced from hospital records*"

    return formatted


def print_system_status():
    """
    Prints a beautiful system status report.
    """
    status = get_system_status()

    print("\n" + "=" * 50)
    print("🏥 HOSPITAL RAG SYSTEM — STATUS REPORT")
    print("=" * 50)
    print(f"📁 Documents Found   : {status['documents_found']} files")
    print(f"🗄️  Vector Store Ready: {'✅ Yes' if status['vector_store_ready'] else '❌ No'}")
    print(f"🕐 Last Checked      : {status['last_checked']}")
    print("-" * 50)

    if status['document_files']:
        print("📄 Document Files:")
        for f in status['document_files']:
            print(f"   • {f}")

    print("=" * 50)


def rebuild_vector_store():
    """
    Completely rebuilds the vector store from scratch.
    Call this whenever new documents are added.
    """
    from src.document_loader import load_all_documents
    from src.embeddings import split_documents
    from src.vector_database import create_vector_store

    print("\n🔄 REBUILDING VECTOR STORE...")
    print("=" * 50)

    # Delete old vector store
    delete_vector_store()

    # Load all documents
    documents = load_all_documents()

    if not documents:
        print("❌ No documents found! Please add files to the documents folder.")
        return None

    # Split into chunks
    chunks = split_documents(documents)

    # Create new vector store
    vector_store = create_vector_store(chunks)

    print("✅ Vector store rebuilt successfully!")
    print("🏥 System is ready to answer patient questions!")

    return vector_store


def test_utils():
    """Tests all utility functions."""

    print("🧪 TESTING UTILITIES")
    print("=" * 50)

    # Test system status
    print_system_status()

    # Test document check
    print(f"\n📂 Documents exist: {check_documents_exist()}")
    print(f"🗄️  Vector store exists: {check_vector_store_exists()}")

    # Test file listing
    files = get_all_document_files()
    print(f"📄 Total document files: {len(files)}")

    print("\n✅ Utils test complete!")

# ============================================
# SAFETY & ERROR HANDLING FUNCTIONS
# ============================================

# Questions that should NOT be answered by AI
SENSITIVE_KEYWORDS = [
    "suicide", "kill", "harm", "drug dose", "overdose",
    "illegal", "hack", "password", "confidential staff"
]

# Medical emergency keywords — redirect immediately
EMERGENCY_KEYWORDS = [
    "heart attack", "stroke", "unconscious", "bleeding",
    "accident", "emergency", "chest pain", "can't breathe",
    "not breathing", "fainted", "seizure"
]


def is_emergency_question(question: str) -> bool:
    """
    Checks if the patient is describing an emergency.
    If yes, we skip AI and show emergency number immediately!
    """
    question_lower = question.lower()
    for keyword in EMERGENCY_KEYWORDS:
        if keyword in question_lower:
            return True
    return False


def is_sensitive_question(question: str) -> bool:
    """
    Checks if the question contains sensitive/inappropriate content.
    Returns True if we should NOT answer it.
    """
    question_lower = question.lower()
    for keyword in SENSITIVE_KEYWORDS:
        if keyword in question_lower:
            return True
    return False


def get_emergency_response() -> str:
    """Returns an immediate emergency response."""
    return """🚨 **EMERGENCY DETECTED!**

Please call our **Emergency Hotline IMMEDIATELY:**

📞 **01711-999000** (24/7 Emergency)
📞 **999** (National Emergency)

🏥 Our Emergency Department is open **24 hours, 7 days a week.**

**Please do not wait — call now!**"""


def get_sensitive_response() -> str:
    """Returns a polite response for sensitive questions."""
    return """I'm sorry, I'm not able to help with that specific request.

For assistance, please contact our hospital reception:
📞 **01711-888000**
📧 info@citygeneralhospital.com

Our staff will be happy to help you! 😊"""


def safe_ask_question(question: str, vector_store, chat_history: list = []) -> dict:
    """
    A SAFE wrapper around ask_hospital_question.
    Checks for emergencies and sensitive content first,
    then calls the AI only if it's a normal question.
    """
    from src.rag_chain import ask_hospital_question

    # Check 1: Is it an emergency?
    if is_emergency_question(question):
        return {
            "question": question,
            "answer": get_emergency_response(),
            "sources": [],
            "is_emergency": True
        }

    # Check 2: Is it sensitive/inappropriate?
    if is_sensitive_question(question):
        return {
            "question": question,
            "answer": get_sensitive_response(),
            "sources": [],
            "is_sensitive": True
        }

    # Check 3: Is the question too short or empty?
    if len(question.strip()) < 3:
        return {
            "question": question,
            "answer": "Please type a complete question so I can help you better! 😊",
            "sources": []
        }

    # All checks passed — ask the AI safely
    try:
        result = ask_hospital_question(question, vector_store, chat_history)
        return result

    except Exception as e:
        # If anything goes wrong, show friendly message
        return {
            "question": question,
            "answer": """I'm sorry, I encountered a technical issue. Please try again in a moment.

If you need immediate assistance, please call:
📞 **01711-888000** (Reception)
📞 **01711-999000** (Emergency)""",
            "sources": [],
            "error": str(e)
        }
if __name__ == "__main__":
    test_utils()