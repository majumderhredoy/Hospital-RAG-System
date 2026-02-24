# ============================================
# HOSPITAL RAG SYSTEM - Full System Test
# ============================================
# Run this file to test every part of the system
# before going live in a real hospital!

import sys
import os

print("\n" + "="*60)
print("🏥 HOSPITAL RAG SYSTEM — FULL SYSTEM TEST")
print("="*60)

passed = 0
failed = 0


def test(name, func):
    """Helper to run a test and show result."""
    global passed, failed
    try:
        func()
        print(f"  ✅ PASS: {name}")
        passed += 1
    except Exception as e:
        print(f"  ❌ FAIL: {name}")
        print(f"     Error: {e}")
        failed += 1


# ============================================
# TEST 1: Environment Variables
# ============================================
print("\n📋 TEST GROUP 1: Environment Setup")
print("-" * 40)

from dotenv import load_dotenv
load_dotenv()

def test_groq_key():
    key = os.getenv("GROQ_API_KEY")
    assert key, "GROQ_API_KEY missing from .env!"
    assert key.startswith("gsk_"), "GROQ_API_KEY format looks wrong!"

def test_env_hospital_name():
    name = os.getenv("HOSPITAL_NAME")
    assert name, "HOSPITAL_NAME missing from .env!"

test("GROQ API Key exists", test_groq_key)
test("Hospital name configured", test_env_hospital_name)


# ============================================
# TEST 2: Documents
# ============================================
print("\n📋 TEST GROUP 2: Hospital Documents")
print("-" * 40)

from src.utils import check_documents_exist, get_all_document_files

def test_documents_exist():
    assert check_documents_exist(), "No documents found in documents/ folder!"

def test_correct_document_count():
    files = get_all_document_files()
    assert len(files) >= 3, f"Expected at least 3 documents, found {len(files)}"

def test_doctors_document():
    files = get_all_document_files()
    has_doctors = any("doctors" in f for f in files)
    assert has_doctors, "No doctors document found!"

def test_services_document():
    files = get_all_document_files()
    has_services = any("services" in f for f in files)
    assert has_services, "No services document found!"

test("Documents folder exists", test_documents_exist)
test("Minimum 3 documents present", test_correct_document_count)
test("Doctors document exists", test_doctors_document)
test("Services document exists", test_services_document)


# ============================================
# TEST 3: Document Loading
# ============================================
print("\n📋 TEST GROUP 3: Document Loading")
print("-" * 40)

from src.document_loader import load_all_documents

def test_load_documents():
    docs = load_all_documents()
    assert len(docs) > 0, "No documents loaded!"

def test_document_has_content():
    docs = load_all_documents()
    for doc in docs:
        assert len(doc.page_content) > 10, "Document appears empty!"

test("Documents load successfully", test_load_documents)
test("Documents have content", test_document_has_content)


# ============================================
# TEST 4: Text Splitting
# ============================================
print("\n📋 TEST GROUP 4: Text Splitting")
print("-" * 40)

from src.embeddings import split_documents

def test_splitting():
    docs = load_all_documents()
    chunks = split_documents(docs)
    assert len(chunks) > 0, "No chunks created!"

def test_chunk_size():
    docs = load_all_documents()
    chunks = split_documents(docs)
    for chunk in chunks:
        assert len(chunk.page_content) <= 1200, "Chunk too large!"

test("Documents split into chunks", test_splitting)
test("Chunk sizes are correct", test_chunk_size)


# ============================================
# TEST 5: Vector Store
# ============================================
print("\n📋 TEST GROUP 5: Vector Store")
print("-" * 40)

from src.utils import check_vector_store_exists
from src.vector_database import load_vector_store, search_documents

def test_vector_store_exists():
    assert check_vector_store_exists(), "Vector store not found! Run rebuild first."

def test_vector_store_loads():
    vs = load_vector_store()
    assert vs is not None, "Vector store failed to load!"

def test_search_works():
    vs = load_vector_store()
    results = search_documents("cardiologist", vs, k=2)
    assert len(results) > 0, "Search returned no results!"

def test_search_relevance():
    vs = load_vector_store()
    results = search_documents("cardiologist doctor heart", vs, k=3)
    combined = " ".join([r.page_content.lower() for r in results])
    assert "cardio" in combined or "heart" in combined or "doctor" in combined, \
        "Search results don't seem relevant!"

test("Vector store exists on disk", test_vector_store_exists)
test("Vector store loads correctly", test_vector_store_loads)
test("Search returns results", test_search_works)
test("Search results are relevant", test_search_relevance)


# ============================================
# TEST 6: Safety Filters
# ============================================
print("\n📋 TEST GROUP 6: Safety Filters")
print("-" * 40)

from src.utils import is_emergency_question, is_sensitive_question

def test_emergency_detection():
    assert is_emergency_question("I am having chest pain"), \
        "Emergency not detected!"

def test_emergency_detection_2():
    assert is_emergency_question("patient is unconscious"), \
        "Emergency not detected!"

def test_normal_not_emergency():
    assert not is_emergency_question("What time does the doctor arrive?"), \
        "Normal question wrongly flagged as emergency!"

def test_sensitive_detection():
    assert is_sensitive_question("what is the drug overdose amount"), \
        "Sensitive question not detected!"

test("Emergency keywords detected", test_emergency_detection)
test("Emergency keywords detected (2)", test_emergency_detection_2)
test("Normal questions not flagged", test_normal_not_emergency)
test("Sensitive content detected", test_sensitive_detection)


# ============================================
# TEST 7: RAG Chain (AI Answers)
# ============================================
print("\n📋 TEST GROUP 7: AI Answer Generation")
print("-" * 40)

from src.rag_chain import ask_hospital_question

def test_ai_answers():
    vs = load_vector_store()
    result = ask_hospital_question("Is there a cardiologist?", vs)
    assert "answer" in result, "No answer key in result!"
    assert len(result["answer"]) > 20, "Answer too short!"

def test_ai_knows_cardiology():
    vs = load_vector_store()
    result = ask_hospital_question("Tell me about cardiology department", vs)
    answer_lower = result["answer"].lower()
    assert any(word in answer_lower for word in ["cardio", "heart", "doctor", "dr."]), \
        "AI doesn't seem to know about cardiology!"

def test_sources_returned():
    vs = load_vector_store()
    result = ask_hospital_question("What services do you offer?", vs)
    assert "sources" in result, "No sources returned!"

test("AI generates answers", test_ai_answers)
test("AI knows hospital content", test_ai_knows_cardiology)
test("Sources are returned", test_sources_returned)


# ============================================
# FINAL RESULTS
# ============================================
total = passed + failed
print("\n" + "="*60)
print("📊 FINAL TEST RESULTS")
print("="*60)
print(f"  ✅ Passed : {passed}/{total}")
print(f"  ❌ Failed : {failed}/{total}")
print(f"  📊 Score  : {round((passed/total)*100)}%")
print("="*60)

if failed == 0:
    print("\n🎉 ALL TESTS PASSED! System is ready for hospital use!")
else:
    print(f"\n⚠️  {failed} test(s) failed. Please fix before going live.")

print("="*60 + "\n")